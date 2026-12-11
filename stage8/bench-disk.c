/*
 * stage8/bench-disk.c - ring 8d's disk bench, its TCG plugin (stage8/plan-8d.md,
 * item 9; plans/parts/disk.md, "Measures"; deviation 6: this source is frozen
 * with the bench, its .so is built at run time under an out/ folder and never
 * committed).
 *
 * Loaded into the bench's QEMU (-icount shift=0,sleep=off, -smp 1). It counts
 * every instruction the bench's image runs, inline and per instruction, so a
 * rep instruction counts once for each iteration. The marker instructions are
 * not counted. The markers are 7-byte NOPs, 0F 1F 80 <disp32>, with the
 * disp32 0x8D00kkaa: kk the kind, aa its argument.
 *
 *   K_BEGIN, K_END   bracket one call into a driver's xfer
 *   K_BLOCK <tag>    a block starts (tag N, G or C)
 *   K_ABAR           the next MMIO access in the image is the bench's own
 *                    load of the HBA's CAP register: its address is the ABAR
 *   K_DONE           the bench is done
 *
 * The split of a call (disk.md, "Measures"; PARTS.md, the disk part's rule 8):
 *   - an issue is a store of a non-zero value to PxCI of the bench's port;
 *   - its wait opens at the first load of PxCI after that store, and runs to
 *     the first load of PxCI that shows every bit issued since the last
 *     clear clear. What the driver runs between the store and that first
 *     load is work (the orchestrator's ruling A, 11 December 2026). A store
 *     while a wait is pending or open adds its bits to that wait;
 *   - a call's wait is the sum of its waits. A wait never seen clear by the
 *     end of the call is not a wait: its instructions are work;
 *   - the work is every other instruction of the call.
 * Only PxCI and PxTFD of the port at ABAR + 0x100 + port * 0x80 are read.
 * Every MMIO access inside a call that is not in the ABAR's 0x1100 bytes is
 * counted as foreign and reported; it is work like any other instruction.
 *
 * Args: out=<file>, lo=<hex>, hi=<hex> (the image's range), port=<n>.
 * Output lines:
 *   abar <hex>
 *   B <tag>
 *   c <work> <wait> <issues> <clears> <ci_loads> <tfd_loads> <bsy> <foreign> <flags>
 *       flags: 1 no issue; 2 a wait never seen clear
 *   done <count>
 *   exit
 */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <glib.h>
#include <qemu-plugin.h>

QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;

#define K_BEGIN 1
#define K_END   2
#define K_BLOCK 3
#define K_DONE  4
#define K_ABAR  5

#define PX_TFD  0x20
#define PX_CI   0x38

static struct qemu_plugin_scoreboard *sb;
static qemu_plugin_u64 cnt;
static FILE *out;
static uint64_t lo, hi;
static int port = -1;

static uint64_t abar;                   /* 0 until K_ABAR's access is seen */
static int abar_next;
static uint64_t ci_pa, tfd_pa;

static int in_call;
static uint64_t t_begin, t_issue, wait_sum, issued;
static int waiting;
static unsigned issues, clears, ci_r, tfd_r, bsy, foreign;

static uint64_t now(unsigned vcpu) { return qemu_plugin_u64_get(cnt, vcpu); }

static void marker(unsigned int vcpu, void *udata)
{
    uint32_t code = (uint32_t)(uintptr_t)udata;
    unsigned kind = (code >> 8) & 0xff, arg = code & 0xff;
    uint64_t t = now(vcpu);

    if (kind == K_BEGIN) {
        in_call = 1;
        t_begin = t;
        waiting = 0;
        wait_sum = issued = 0;
        issues = clears = ci_r = tfd_r = bsy = foreign = 0;
    } else if (kind == K_END) {
        int flags = 0;
        uint64_t total = in_call ? t - t_begin : 0;
        if (!issues)
            flags |= 1;
        if (waiting)
            flags |= 2;
        if (!in_call)
            flags |= 4;
        fprintf(out, "c %" PRIu64 " %" PRIu64 " %u %u %u %u %u %u %d\n",
                total - wait_sum, wait_sum, issues, clears, ci_r, tfd_r, bsy, foreign, flags);
        in_call = 0;
        waiting = 0;
    } else if (kind == K_BLOCK) {
        fprintf(out, "B %c\n", arg);
    } else if (kind == K_ABAR) {
        abar_next = 1;
    } else if (kind == K_DONE) {
        fprintf(out, "done %" PRIu64 "\n", t);
        fflush(out);
    }
}

static uint64_t value_of(qemu_plugin_meminfo_t info)
{
    qemu_plugin_mem_value v = qemu_plugin_mem_get_value(info);
    switch (v.type) {
    case QEMU_PLUGIN_MEM_VALUE_U8: return v.data.u8;
    case QEMU_PLUGIN_MEM_VALUE_U16: return v.data.u16;
    case QEMU_PLUGIN_MEM_VALUE_U32: return v.data.u32;
    case QEMU_PLUGIN_MEM_VALUE_U64: return v.data.u64;
    default: return v.data.u128.low;
    }
}

static void mem(unsigned int vcpu, qemu_plugin_meminfo_t info, uint64_t vaddr, void *udata)
{
    struct qemu_plugin_hwaddr *hw = qemu_plugin_get_hwaddr(info, vaddr);
    if (!hw || !qemu_plugin_hwaddr_is_io(hw))
        return;
    uint64_t pa = qemu_plugin_hwaddr_phys_addr(hw);
    if (abar_next) {
        abar_next = 0;
        abar = pa;
        ci_pa = abar + 0x100 + (uint64_t)port * 0x80 + PX_CI;
        tfd_pa = abar + 0x100 + (uint64_t)port * 0x80 + PX_TFD;
        fprintf(out, "abar %" PRIx64 "\n", abar);
        return;
    }
    if (!in_call)
        return;
    if (!abar || pa < abar || pa >= abar + 0x1100) {
        foreign++;
        return;
    }
    int store = qemu_plugin_mem_is_store(info);
    uint64_t val = value_of(info);
    if (pa == ci_pa) {
        if (store) {
            if (val) {
                issues++;
                if (!waiting) {
                    waiting = 1;
                    t_issue = 0;        /* opened by the first PxCI load (ruling A) */
                    issued = val;
                } else {
                    issued |= val;
                }
            }
        } else {
            ci_r++;
            if (waiting && !t_issue)
                t_issue = now(vcpu);
            if (waiting && (val & issued) == 0) {
                wait_sum += now(vcpu) - t_issue;
                waiting = 0;
                issued = 0;
                clears++;
            }
        }
    } else if (pa == tfd_pa && !store) {
        tfd_r++;
        if (val & 0x80)
            bsy++;
    }
}

static int is_marker(struct qemu_plugin_insn *insn, uint32_t *code)
{
    uint8_t b[7];
    if (qemu_plugin_insn_size(insn) != 7 || qemu_plugin_insn_data(insn, b, 7) != 7)
        return 0;
    if (b[0] != 0x0F || b[1] != 0x1F || b[2] != 0x80 || b[5] != 0x00 || b[6] != 0x8D)
        return 0;
    *code = ((uint32_t)b[4] << 8) | b[3];
    return 1;
}

static void tb_trans(struct qemu_plugin_tb *tb, void *ud)
{
    size_t n = qemu_plugin_tb_n_insns(tb);
    for (size_t i = 0; i < n; i++) {
        struct qemu_plugin_insn *insn = qemu_plugin_tb_get_insn(tb, i);
        uint64_t va = qemu_plugin_insn_vaddr(insn);
        uint32_t code;
        if (va < lo || va >= hi)
            continue;
        if (is_marker(insn, &code)) {
            qemu_plugin_register_vcpu_insn_exec_cb(insn, marker, QEMU_PLUGIN_CB_NO_REGS,
                                                   (void *)(uintptr_t)code);
            continue;
        }
        qemu_plugin_register_vcpu_insn_exec_inline_per_vcpu(insn, QEMU_PLUGIN_INLINE_ADD_U64, cnt, 1);
        qemu_plugin_register_vcpu_mem_cb(insn, mem, QEMU_PLUGIN_CB_NO_REGS, QEMU_PLUGIN_MEM_RW, NULL);
    }
}

static void at_exit(void *p)
{
    if (out) {
        fprintf(out, "exit\n");
        fclose(out);
        out = NULL;
    }
}

QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id, const qemu_info_t *info,
                                           int argc, char **argv)
{
    const char *path = NULL;
    for (int i = 0; i < argc; i++) {
        if (!strncmp(argv[i], "out=", 4))
            path = argv[i] + 4;
        else if (!strncmp(argv[i], "lo=", 3))
            lo = strtoull(argv[i] + 3, NULL, 16);
        else if (!strncmp(argv[i], "hi=", 3))
            hi = strtoull(argv[i] + 3, NULL, 16);
        else if (!strncmp(argv[i], "port=", 5))
            port = atoi(argv[i] + 5);
    }
    if (!path || !hi || hi <= lo || port < 0 || port > 31)
        return -1;
    out = fopen(path, "w");
    if (!out)
        return -1;
    sb = qemu_plugin_scoreboard_new(sizeof(uint64_t));
    cnt = qemu_plugin_scoreboard_u64(sb);
    qemu_plugin_register_vcpu_tb_trans_cb(id, tb_trans, NULL);
    qemu_plugin_register_atexit_cb(id, at_exit, NULL);
    return 0;
}
