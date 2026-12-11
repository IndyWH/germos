; ============================================================================
; stage8/rehearse8d.asm - the disk part's turns in the twin, the guest half of
; stage8/rehearse8d.py (stage8/plan-8d.md, item 10). Built by that script for
; one boot; never flashed, never a seed.
;
; The twin's machine (q35, IvyBridge), the ESP on virtio-blk, the disk alone
; on the ICH9 AHCI at port PORT, holding whatever the seed's own boots left
; there. The referee is the old driver, cut verbatim from stage8/loader.asm
; by stage8/bench-disk.py's cut_old_driver (olddriver.inc), inside a harness
; that turns its ERR: stops into codes. The part (PART) is placed once into a
; zeroed 64 KB region, with its own zeroed 16-page pool, as a boot loads it.
;
; It does what the ring 8d section of stage8/PARTS.md says the seed does
; with a disk part, with the old driver as the referee:
;   - the handover: the four key sectors (LBA 0, 1, 2048, 34816) and the
;     fingerprints of every used sector (copies, by the old driver; the
;     host names the sectors), and the notebook's first free sector;
;   - a turn: init(svc, port), the part's xfers, then the take-back: the
;     port stopped (ST, CR; FRE, FR) with 500 ms bounds, BSY and DRQ looked
;     at, one COMRESET when the stop failed, BSY or DRQ stayed, or the part
;     failed (codes 2-4), and the old driver's own port open;
;   - after every turn: the key sectors against their copies, and the first
;     free sector still not a valid record;
; MODE 1, shadow: the sweep (1,024 chunks of 64 sectors from LBA 2,048: the
;   old driver reads A, the part's turn reads B, the checks, A against B,
;   and on a difference the old driver reads again into C to tell a misread
;   from a write), the time limit (from the 8th chunk, the part's running
;   total more than 3 times the old driver's), then the script's real reads,
;   each made by both drivers and compared. health() is never called.
; MODE 2, live: the script's commands as a live boot makes them: a read by
;   the part (checked here against the old driver's read, which the seed
;   does not do live: a rehearsal checks more), a write by the part (read
;   back at once by the old driver against the script's own bytes, the
;   written sector's fingerprint updated), a flush by the old driver on its
;   own turn; health(svc) at the end of every part turn, before the
;   take-back, answering 0.
; Both modes end with the fingerprints checked (the health mark), and the
; pet's outside check (PxIS.TFES, PxTFD.ERR, PxSERR bits 11-8) is read at
; every take-back, before the port is touched.
; The first finding stops the part's turns, as the seed's does:
;   finding <word> <lba> with <word> read, wrote, failed, slow, health, pet.
;
; Serial lines (hex numbers): "rehearse: region <addr>", "port <p> sectors
; <n>", "handover <keys> <fps> <free>", "c <chunk>" before each chunk's turn
; (so a hang shows where), "sweep: <chunks> <old ms> <part ms>", "o <i> <op>
; <lba> <code> <health>" for each live command, "reads <n>", "finding ...",
; "x <vector> <rip - region>" on an exception (exit 0x35), "rehearse: fail
; <step> <code>" (exit 0x30), and "rehearse: done <findings>" (exit 0x31,
; QEMU's 99). Any other end, a hang above all, is the host's timeout.
;
; Script (the host's, 4 KB aligned): +0 commands, +4 writes, +8 the data's
; offset, +12 the notebook's first free record (its LBA is 2048 + it), +16
; the fingerprint sectors, +20 their list's offset; the commands from +64,
; 16 bytes each (op, data index, LBA); the list of dq LBAs; the writes' data,
; 512 bytes each. op 0 reads, 1 writes, 2 is the old driver's flush.
; ============================================================================

bits 64
default rel
org 0

%define IMAGE_BASE      0x0000000000400000
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000
%define COM1            0x3F8
%define DEBUG_EXIT      0xF4
%define REGION_SIZE     65536
%define POOL_PAGES      16
%define CHUNKS          1024
%define CHUNK           64
%define SWEEP_FIRST     2048
%define NOTES_FIRST     2048
%define PX_SCTL         0x2C
%define FP_MAX          1024
%define TAKE_MS         500
%define LIMIT_FROM      7               ; the 8th chunk, counted from 0
%define LIMIT_X         3
%define SERR_BLOCK      0x00000F00      ; PxSERR bits 11, 10, 9 and 8

; the findings, in the words of stage8/PARTS.md's ring 8d section
%define F_READ          1
%define F_WROTE         2
%define F_FAILED        3
%define F_SLOW          4
%define F_HEALTH        5
%define F_PET           6

%include "consts.inc"

%ifndef PORT
%error "PORT, MODE, PART and SCRIPT are given on the command line"
%endif

dos_header:
        db      'MZ'
        times   0x3C-($-$$) db 0
        dd      pe_header
pe_header:
        db      'PE', 0, 0
        dw      0x8664
        dw      2
        dd      0, 0, 0
        dw      opt_header_end - opt_header
        dw      0x022F
opt_header:
        dw      0x020B
        db      0, 0
        dd      text_size
        dd      data_raw_size
        dd      bss_size
        dd      efi_main
        dd      text_start
        dq      IMAGE_BASE
        dd      SECT_ALIGN
        dd      FILE_ALIGN
        dw      0, 0, 0, 0, 0, 0
        dd      0
        dd      image_size
        dd      headers_size
        dd      0
        dw      10
        dw      0
        dq      0x10000, 0x10000, 0x10000, 0x10000
        dd      0
        dd      16
        times   16 dq 0
opt_header_end:
section_table:
        db      '.text', 0, 0, 0
        dd      text_size, text_start, text_size, text_start
        dd      0, 0
        dw      0, 0
        dd      0x60000020
        db      '.data', 0, 0, 0
        dd      data_virt_size, data_start, data_raw_size, data_start
        dd      0, 0
        dw      0, 0
        dd      0xC0000040
        align   FILE_ALIGN, db 0
headers_size    equ     $ - $$

; ===========================================================================
text_start:

efi_main:
        cli
        cld
        lea     rsp, [stack_top]
        lea     rdi, [pml4]             ; the first 4 GB, identity-mapped, 2 MB pages
        xor     eax, eax
        mov     ecx, 4096 * 6
        rep     stosb
        lea     rbx, [pdpt]
        lea     rax, [rbx + 3]
        lea     rcx, [pml4]
        mov     [rcx], rax
        lea     rsi, [pds]
        xor     edx, edx
.pdpt:
        lea     rax, [rsi + 3]
        mov     [rbx + rdx * 8], rax
        mov     rax, rdx
        shl     rax, 30
        or      rax, 0x83
        xor     ecx, ecx
.pd:
        mov     [rsi + rcx * 8], rax
        add     rax, 0x200000
        inc     ecx
        cmp     ecx, 512
        jb      .pd
        add     rsi, 4096
        inc     edx
        cmp     edx, 4
        jb      .pdpt
        lea     rax, [pml4]
        mov     cr3, rax

        call    idt_setup
        call    serial_init
        lea     rsi, [msg_hello]
        call    puts
        lea     rax, [region]
        call    puthex
        call    newline
        call    calibrate
        call    svc_build
        call    find_ahci
        mov     edi, 1
        test    eax, eax
        jnz     fail
        mov     eax, PORT
        call    gen_open_guarded
        mov     edi, 2
        test    eax, eax
        jnz     fail
        call    identify_guarded
        mov     edi, 3
        test    eax, eax
        jnz     fail
        mov     eax, [ahci_sectors]
        mov     [svc + 64], rax
        lea     rsi, [msg_port]
        call    puts
        mov     eax, PORT
        call    puthex
        lea     rsi, [msg_sectors]
        call    puts
        mov     eax, [ahci_sectors]
        call    puthex
        call    newline
        call    place
        call    handover
%if MODE == 1
        call    sweep
        call    real_reads
%else
        call    live
%endif
        call    fp_check                ; the health mark
        lea     rsi, [msg_done]
        call    puts
        mov     rax, [nfind]
        call    puthex
        call    newline
        mov     al, 0x31
        out     DEBUG_EXIT, al
.dead:  hlt
        jmp     .dead

; fail - EDI = the step, EAX = its code: the harness itself could not go on.
fail:
        mov     [fail_code], rax
        mov     [fail_step], rdi
        lea     rsi, [msg_fail]
        call    puts
        mov     rax, [fail_step]
        call    puthex
        mov     al, ' '
        call    putc
        mov     rax, [fail_code]
        call    puthex
        call    newline
        mov     al, 0x30
        out     DEBUG_EXIT, al
.dead:  hlt
        jmp     .dead

; ---------------------------------------------------------- exceptions ---
idt_setup:
        lea     rdi, [idt]
        lea     rsi, [stubs]
        mov     dx, cs
        xor     ecx, ecx
.g:
        mov     rax, rsi
        mov     [rdi], ax
        mov     [rdi + 2], dx
        mov     word [rdi + 4], 0x8E00
        shr     rax, 16
        mov     [rdi + 6], ax
        shr     rax, 16
        mov     [rdi + 8], eax
        mov     dword [rdi + 12], 0
        add     rdi, 16
        add     rsi, 16
        inc     ecx
        cmp     ecx, 32
        jb      .g
        lea     rax, [idt]
        mov     [idtr + 2], rax
        mov     word [idtr], 32 * 16 - 1
        lidt    [idtr]
        ret

        align   16
stubs:
%assign v 0
%rep 32
        align   16, db 0x90
%if v == 8 || v == 10 || v == 11 || v == 12 || v == 13 || v == 14 || v == 17 || v == 21
        push    qword v
%else
        push    qword 0
        push    qword v
%endif
        jmp     exc_common
%assign v v + 1
%endrep

exc_common:
        pop     qword [exc_vec]
        pop     qword [exc_err]
        pop     qword [exc_rip]
        lea     rsp, [stack_top]
        lea     rsi, [msg_exc]
        call    puts
        mov     rax, [exc_vec]
        call    puthex
        mov     al, ' '
        call    putc
        mov     rax, [exc_rip]
        lea     rdx, [region]
        sub     rax, rdx
        call    puthex
        call    newline
        mov     al, 0x35
        out     DEBUG_EXIT, al
.dead:  hlt
        jmp     .dead

; calibrate - tsc_per_ms against 50 ms of the PIT.
calibrate:
        call    tsc
        mov     [t0], rax
        mov     ecx, 50
.w:     mov     ax, 1193
        push    rcx
        call    pit_wait
        pop     rcx
        dec     ecx
        jnz     .w
        call    tsc
        sub     rax, [t0]
        xor     edx, edx
        mov     ecx, 50
        div     rcx
        mov     [tsc_per_ms], rax
        ret

tsc:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        ret

; place - the part, once, into the zeroed region: its three entries.
place:
        lea     rsi, [part]
        lea     rdi, [region]
        mov     ecx, part_len
        rep     movsb
        lea     rdi, [region]
        mov     eax, [rdi + 20]
        add     rax, rdi
        mov     [p_init], rax
        mov     eax, [rdi + 24]
        add     rax, rdi
        mov     [p_xfer], rax
        mov     eax, [rdi + 28]
        add     rax, rdi
        mov     [p_health], rax
        ret

; ------------------------------------------------------------ the part ---
; Each call keeps nothing but RSP: the harness's state lives in memory.
part_init:
        lea     rdi, [svc]
        mov     esi, PORT
        call    [p_init]
        ret

; part_xfer - EDI = op, RSI = lba, RDX = buf: RAX = the part's code.
part_xfer:
        lea     rcx, [svc]
        call    [p_xfer]
        ret

part_health:
        lea     rdi, [svc]
        call    [p_health]
        ret

; ------------------------------------------------------- the handover ---
handover:
        call    keys_take
        lea     rbx, [script]
        mov     eax, [rbx + 12]
        mov     [free_idx], rax
        mov     eax, [rbx + 16]
        cmp     eax, FP_MAX
        mov     edi, 4
        ja      fail
        mov     [fp_n], rax
        mov     edx, [rbx + 20]
        add     rdx, rbx
        mov     [fp_src], rdx
        mov     qword [j], 0
.fp:
        mov     rax, [j]
        cmp     rax, [fp_n]
        jae     .fp_done
        mov     rdx, [fp_src]
        mov     rsi, [rdx + rax * 8]
        lea     rdx, [fplba]
        mov     [rdx + rax * 8], rsi
        shl     rax, 9
        lea     rdx, [fpcopy]
        add     rdx, rax
        xor     edi, edi
        call    gen_xfer
        mov     edi, 5
        test    eax, eax
        jnz     fail
        inc     qword [j]
        jmp     .fp
.fp_done:
        lea     rsi, [msg_handover]
        call    puts
        mov     eax, 4
        call    puthex
        mov     al, ' '
        call    putc
        mov     rax, [fp_n]
        call    puthex
        mov     al, ' '
        call    putc
        mov     rax, [free_idx]
        call    puthex
        call    newline
        ret

keys_take:
        mov     qword [kidx], 0
.k:
        mov     rbx, [kidx]
        lea     rdx, [keycopy]
        mov     rax, rbx
        shl     rax, 9
        add     rdx, rax
        lea     rax, [keylbas]
        mov     rsi, [rax + rbx * 8]
        xor     edi, edi
        call    gen_xfer
        mov     edi, 6
        test    eax, eax
        jnz     fail
        inc     qword [kidx]
        cmp     qword [kidx], 4
        jb      .k
        ret

; ------------------------------------------------------------ findings ---
; finding - EDI = the word's number, RSI = the LBA. Only the first is kept,
; and it ends the part's turns.
finding:
        cmp     qword [nfind], 0
        jne     .out
        mov     [f_what], rdi
        mov     [f_lba], rsi
        inc     qword [nfind]
        lea     rsi, [msg_finding]
        call    puts
        mov     rax, [f_what]           ; the words sit inline, 8 bytes each: no
        shl     rax, 3                  ; absolute address in data (org 0, no relocations)
        lea     rsi, [f_words]
        add     rsi, rax
        call    puts
        mov     al, ' '
        call    putc
        mov     rax, [f_lba]
        call    puthex
        call    newline
.out:
        ret

; turn_checks - after every turn: the key sectors against their copies,
; then the notebook's first free sector still not a valid record.
turn_checks:
        mov     qword [kidx], 0
.k:
        mov     rbx, [kidx]
        lea     rax, [keylbas]
        mov     rsi, [rax + rbx * 8]
        xor     edi, edi
        lea     rdx, [kbuf]
        call    gen_xfer
        mov     edi, 7
        test    eax, eax
        jnz     fail
        mov     rbx, [kidx]
        lea     rsi, [kbuf]
        lea     rdi, [keycopy]
        mov     rax, rbx
        shl     rax, 9
        add     rdi, rax
        mov     ecx, 512
        repe    cmpsb
        je      .next
        mov     rbx, [kidx]
        lea     rax, [keylbas]
        mov     rsi, [rax + rbx * 8]
        mov     edi, F_WROTE
        call    finding
        ret
.next:
        inc     qword [kidx]
        cmp     qword [kidx], 4
        jb      .k
        mov     rsi, [free_idx]
        add     rsi, NOTES_FIRST
        xor     edi, edi
        lea     rdx, [kbuf]
        call    gen_xfer
        mov     edi, 8
        test    eax, eax
        jnz     fail
        lea     rbx, [kbuf]             ; NOTEBOOK.md's record: NOTE, seq, length 1-500, zero
        cmp     dword [rbx], 'NOTE'
        jne     .free_ok
        mov     eax, [rbx + 4]
        cmp     rax, [free_idx]
        jne     .free_ok
        movzx   eax, word [rbx + 8]
        test    eax, eax
        jz      .free_ok
        cmp     eax, 500
        ja      .free_ok
        cmp     word [rbx + 10], 0
        jne     .free_ok
        mov     rsi, [free_idx]
        add     rsi, NOTES_FIRST
        mov     edi, F_WROTE
        call    finding
.free_ok:
        ret

; fp_check - every used sector against its copy, by the old driver.
fp_check:
        mov     qword [j], 0
.f:
        mov     rax, [j]
        cmp     rax, [fp_n]
        jae     .done
        lea     rdx, [fplba]
        mov     rsi, [rdx + rax * 8]
        xor     edi, edi
        lea     rdx, [kbuf]
        call    gen_xfer
        mov     edi, 9
        test    eax, eax
        jnz     fail
        mov     rax, [j]
        shl     rax, 9
        lea     rdi, [fpcopy]
        add     rdi, rax
        lea     rsi, [kbuf]
        mov     ecx, 512
        repe    cmpsb
        je      .next
        mov     rax, [j]
        lea     rdx, [fplba]
        mov     rsi, [rdx + rax * 8]
        mov     edi, F_WROTE
        call    finding
.next:
        inc     qword [j]
        jmp     .f
.done:
        lea     rsi, [msg_fps]
        call    puts
        mov     rax, [fp_n]
        call    puthex
        call    newline
        ret

; fp_update - RSI = an LBA the part wrote and the old driver verified, RDX =
; its 512 bytes: its copy updated, or a new used sector added.
fp_update:
        mov     [u_lba], rsi
        mov     [u_src], rdx
        xor     eax, eax
.s:
        cmp     rax, [fp_n]
        jae     .add
        lea     rdx, [fplba]
        mov     rcx, [rdx + rax * 8]
        cmp     rcx, [u_lba]
        je      .copy
        inc     rax
        jmp     .s
.add:
        cmp     rax, FP_MAX
        mov     edi, 10
        jae     fail
        lea     rdx, [fplba]
        mov     rcx, [u_lba]
        mov     [rdx + rax * 8], rcx
        inc     qword [fp_n]
.copy:
        shl     rax, 9
        lea     rdi, [fpcopy]
        add     rdi, rax
        mov     rsi, [u_src]
        mov     ecx, 512
        rep     movsb
        ret

; ---------------------------------------------------------- the take-back -
; takeback - after a part's turn: the port stopped with bounded waits; the
; pet's outside check read first; one COMRESET when the stop failed, BSY or
; DRQ stayed set, or the part failed ([pcode] 2 to 4); then the old
; driver's own open. RAX = 1 when a reset was needed (a part failure), else 0.
takeback:
        mov     qword [reset_needed], 0
        mov     qword [pet_bad], 0
        mov     rbx, [ahci_abar]
        mov     eax, PORT
        shl     eax, 7
        lea     rbx, [rbx + rax + HBA_PORTS]
        mov     [pregs], rbx
        mov     eax, [rbx + PX_IS]
        test    eax, PXIS_TFES
        jnz     .pet_bad
        mov     eax, [rbx + PX_TFD]
        test    eax, TFD_ERR
        jnz     .pet_bad
        mov     eax, [rbx + PX_SERR]
        test    eax, SERR_BLOCK
        jz      .stop
.pet_bad:
        mov     qword [pet_bad], 1
.stop:
        mov     rbx, [pregs]
        and     dword [rbx + PX_CMD], ~PXCMD_ST
        mov     dword [bit], PXCMD_CR
        call    wait_clear
        jnz     .need
        mov     rbx, [pregs]
        and     dword [rbx + PX_CMD], ~PXCMD_FRE
        mov     dword [bit], PXCMD_FR
        call    wait_clear
        jnz     .need
        mov     rbx, [pregs]
        test    dword [rbx + PX_TFD], TFD_BSY | TFD_DRQ
        jnz     .need
        cmp     qword [pcode], 2
        jb      .open
.need:
        mov     qword [reset_needed], 1
        call    comreset
        test    eax, eax
        jz      .open
        mov     rsi, [cur_lba]
        mov     edi, F_FAILED
        call    finding
        lea     rsi, [msg_reset_failed]
        call    puts
        call    newline
.open:
        mov     eax, PORT
        call    gen_open_guarded
        test    eax, eax
        jz      .opened
        mov     qword [reset_needed], 1
        mov     rsi, [cur_lba]
        mov     edi, F_FAILED
        call    finding
.opened:
        mov     rax, [reset_needed]
        ret

; wait_clear - [bit] in [pregs] PxCMD awaited clear for TAKE_MS. ZF set when clear.
wait_clear:
        call    tsc
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, TAKE_MS
        add     rax, rcx
        mov     [deadline], rax
.w:
        mov     rbx, [pregs]
        mov     eax, [rbx + PX_CMD]
        test    eax, [bit]
        jz      .clear
        call    tsc
        cmp     rax, [deadline]
        jb      .w
        or      eax, 1                  ; ZF clear: it did not
        ret
.clear:
        xor     eax, eax
        ret

; comreset - PxSCTL.DET 1 for 2 ms, then 0, then PxSSTS.DET 3 awaited up to
; 1 s; PxSERR cleared. RAX = 0, or 1 when the link did not come back.
comreset:
        mov     rbx, [pregs]
        and     dword [rbx + PX_CMD], ~(PXCMD_ST | PXCMD_FRE)
        mov     dword [rbx + PX_SCTL], 1
        mov     ax, 1193
        call    pit_wait
        mov     ax, 1193
        call    pit_wait
        mov     rbx, [pregs]
        mov     dword [rbx + PX_SCTL], 0
        mov     ecx, 1000
.w:     mov     rbx, [pregs]
        mov     eax, [rbx + PX_SSTS]
        and     eax, 0xF
        cmp     eax, 3
        je      .up
        push    rcx
        mov     ax, 1193
        call    pit_wait
        pop     rcx
        dec     ecx
        jnz     .w
        mov     eax, 1
        ret
.up:
        mov     rbx, [pregs]
        mov     dword [rbx + PX_SERR], 0xFFFFFFFF
        xor     eax, eax
        ret

; after_turn - the take-back and its verdicts: a failure (a non-zero code,
; or a take-back that needed a reset) is "failed" at [cur_lba]; then the
; checks; then the pet's outside check. ZF set when the turn was clean.
after_turn:
        call    takeback
        cmp     qword [nfind], 0
        jne     .out
        cmp     qword [pcode], 0
        jne     .failed
        test    rax, rax
        jnz     .failed
        call    turn_checks
        cmp     qword [nfind], 0
        jne     .out
        cmp     qword [pet_bad], 0
        je      .out
        mov     rsi, [cur_lba]
        mov     edi, F_PET
        call    finding
        jmp     .out
.failed:
        mov     rsi, [cur_lba]
        mov     edi, F_FAILED
        call    finding
.out:
        cmp     qword [nfind], 0
        ret

; ------------------------------------------------------------ the sweep --
sweep:
        mov     qword [chunk], 0
.chunk:
        cmp     qword [nfind], 0
        jne     .end
        mov     rax, [chunk]
        cmp     rax, CHUNKS
        jae     .end
        shl     rax, 6
        add     rax, SWEEP_FIRST
        mov     [base_lba], rax
        call    tsc
        mov     [t0], rax
        mov     qword [i64], 0
.old:
        mov     rax, [i64]
        cmp     rax, CHUNK
        jae     .old_done
        mov     rsi, [base_lba]
        add     rsi, rax
        shl     rax, 9
        lea     rdx, [buf_a]
        add     rdx, rax
        xor     edi, edi
        call    gen_xfer
        mov     edi, 11
        test    eax, eax
        jnz     fail
        inc     qword [i64]
        jmp     .old
.old_done:
        call    tsc
        sub     rax, [t0]
        add     [old_total], rax
        lea     rdi, [buf_b]
        mov     ecx, CHUNK * 512
        mov     al, 0xCC
        rep     stosb
        mov     al, 'c'
        call    putc
        mov     rax, [chunk]
        call    sp_hex
        call    newline
        mov     qword [pcode], 0
        mov     rax, [base_lba]
        mov     [cur_lba], rax
        call    tsc
        mov     [t1], rax
        call    part_init
        mov     qword [i64], 0
.part:
        mov     rax, [i64]
        cmp     rax, CHUNK
        jae     .part_done
        mov     rsi, [base_lba]
        add     rsi, rax
        mov     [cur_lba], rsi
        shl     rax, 9
        lea     rdx, [buf_b]
        add     rdx, rax
        xor     edi, edi
        call    part_xfer
        test    rax, rax
        jz      .part_next
        mov     [pcode], rax
        jmp     .part_done
.part_next:
        inc     qword [i64]
        jmp     .part
.part_done:
        call    tsc
        sub     rax, [t1]
        add     [part_total], rax
        call    after_turn
        jnz     .end
        lea     rsi, [buf_a]
        lea     rdi, [buf_b]
        call    first_diff
        cmp     rax, -1
        je      .limit
        mov     [dab], rax
        mov     qword [i64], 0          ; the old driver reads the chunk again
.again:
        mov     rax, [i64]
        cmp     rax, CHUNK
        jae     .again_done
        mov     rsi, [base_lba]
        add     rsi, rax
        shl     rax, 9
        lea     rdx, [buf_c]
        add     rdx, rax
        xor     edi, edi
        call    gen_xfer
        mov     edi, 12
        test    eax, eax
        jnz     fail
        inc     qword [i64]
        jmp     .again
.again_done:
        lea     rsi, [buf_a]
        lea     rdi, [buf_c]
        call    first_diff
        cmp     rax, -1
        jne     .wrote
        mov     rsi, [dab]
        add     rsi, [base_lba]
        mov     edi, F_READ
        call    finding
        jmp     .end
.wrote:
        mov     rsi, rax
        add     rsi, [base_lba]
        mov     edi, F_WROTE
        call    finding
        jmp     .end
.limit:
        cmp     qword [chunk], LIMIT_FROM
        jb      .next
        mov     rax, [old_total]
        imul    rax, rax, LIMIT_X
        cmp     [part_total], rax
        jbe     .next
        mov     rsi, [base_lba]
        mov     edi, F_SLOW
        call    finding
        jmp     .end
.next:
        inc     qword [chunk]
        jmp     .chunk
.end:
        lea     rsi, [msg_sweep]
        call    puts
        mov     rax, [chunk]
        call    puthex
        mov     rax, [old_total]
        xor     edx, edx
        div     qword [tsc_per_ms]
        call    sp_hex
        mov     rax, [part_total]
        xor     edx, edx
        div     qword [tsc_per_ms]
        call    sp_hex
        call    newline
        ret

; first_diff - RSI, RDI = two chunks: RAX = the first sector that differs, or -1.
first_diff:
        xor     edx, edx
.s:     mov     ecx, 512
        push    rsi
        push    rdi
        repe    cmpsb
        pop     rdi
        pop     rsi
        jne     .found
        add     rsi, 512
        add     rdi, 512
        inc     edx
        cmp     edx, CHUNK
        jb      .s
        mov     rax, -1
        ret
.found:
        mov     eax, edx
        ret

; cmd_at - [idx]: RBX = the command's record; [cur_lba] its LBA.
cmd_at:
        mov     rax, [idx]
        shl     rax, 4
        lea     rbx, [script + 64]
        add     rbx, rax
        mov     [cur_rec], rbx
        mov     rax, [rbx + 8]
        mov     [cur_lba], rax
        ret

; data_at - RBX = a write's record: RAX = its 512 bytes in the script.
data_at:
        mov     eax, [rbx + 4]
        shl     rax, 9
        lea     rdx, [script]
        add     rax, rdx
        mov     edx, [script + 8]
        add     rax, rdx
        ret

; ----------------------------------------------- shadow: the real reads --
real_reads:
        mov     qword [idx], 0
.r:
        cmp     qword [nfind], 0
        jne     .done
        mov     rax, [idx]
        cmp     eax, [script]
        jae     .done
        call    cmd_at
        mov     edi, 13
        cmp     dword [rbx], 0          ; shadow makes reads only
        jne     fail
        mov     rsi, [cur_lba]
        xor     edi, edi
        lea     rdx, [rbuf]
        call    gen_xfer
        mov     edi, 14
        test    eax, eax
        jnz     fail
        lea     rdi, [rbuf2]
        mov     ecx, 512
        mov     al, 0xCC
        rep     stosb
        mov     qword [pcode], 0
        call    part_init
        mov     rsi, [cur_lba]
        xor     edi, edi
        lea     rdx, [rbuf2]
        call    part_xfer
        mov     [pcode], rax
        call    after_turn
        jnz     .done
        lea     rsi, [rbuf]
        lea     rdi, [rbuf2]
        mov     ecx, 512
        repe    cmpsb
        je      .same
        mov     rsi, [cur_lba]          ; the old driver reads it again
        xor     edi, edi
        lea     rdx, [kbuf]
        call    gen_xfer
        mov     edi, 15
        test    eax, eax
        jnz     fail
        lea     rsi, [rbuf]
        lea     rdi, [kbuf]
        mov     ecx, 512
        repe    cmpsb
        mov     edi, F_READ
        je      .found
        mov     edi, F_WROTE
.found:
        mov     rsi, [cur_lba]
        call    finding
        jmp     .done
.same:
        inc     qword [reads_ok]
        inc     qword [idx]
        jmp     .r
.done:
        lea     rsi, [msg_reads]
        call    puts
        mov     rax, [reads_ok]
        call    puthex
        call    newline
        ret

; ----------------------------------------------------------- live turns --
live:
        mov     qword [idx], 0
.rec:
        cmp     qword [nfind], 0
        jne     .done
        mov     rax, [idx]
        cmp     eax, [script]
        jae     .done
        call    cmd_at
        mov     qword [pcode], 0
        mov     qword [hcode], -1
        mov     eax, [rbx]
        cmp     eax, 2
        je      .flush
        cmp     eax, 1
        je      .write
        ja      .bad
        ; a read by the part, into the caller's buffer
        lea     rdi, [rbuf]
        mov     ecx, 512
        mov     al, 0xCC
        rep     stosb
        call    part_init
        mov     rsi, [cur_lba]
        xor     edi, edi
        lea     rdx, [rbuf]
        call    part_xfer
        mov     [pcode], rax
        call    part_health
        mov     [hcode], rax
        call    after_turn
        jnz     .line
        mov     rsi, [cur_lba]
        xor     edi, edi
        lea     rdx, [rbuf2]
        call    gen_xfer
        mov     edi, 16
        test    eax, eax
        jnz     fail
        lea     rsi, [rbuf]
        lea     rdi, [rbuf2]
        mov     ecx, 512
        repe    cmpsb
        je      .health
        mov     rsi, [cur_lba]
        mov     edi, F_READ
        call    finding
        jmp     .line
.write:
        mov     rbx, [cur_rec]
        call    data_at
        mov     rsi, rax
        lea     rdi, [wbuf]             ; the caller's buffer
        mov     ecx, 512
        rep     movsb
        call    part_init
        mov     rsi, [cur_lba]
        mov     edi, 1
        lea     rdx, [wbuf]
        call    part_xfer
        mov     [pcode], rax
        call    part_health
        mov     [hcode], rax
        call    takeback
        cmp     qword [nfind], 0
        jne     .line
        cmp     qword [pcode], 0
        jne     .failed
        test    rax, rax
        jnz     .failed
        mov     rsi, [cur_lba]          ; read back at once, against the script's bytes
        xor     edi, edi
        lea     rdx, [rbuf2]
        call    gen_xfer
        mov     edi, 17
        test    eax, eax
        jnz     fail
        mov     rbx, [cur_rec]
        call    data_at
        mov     rsi, rax
        lea     rdi, [rbuf2]
        mov     ecx, 512
        repe    cmpsb
        je      .wrote_ok
        mov     rsi, [cur_lba]
        mov     edi, F_WROTE
        call    finding
        jmp     .line
.wrote_ok:
        mov     rax, [free_idx]
        add     rax, NOTES_FIRST
        cmp     rax, [cur_lba]
        jne     .checks
        inc     qword [free_idx]
.checks:
        call    turn_checks
        cmp     qword [nfind], 0
        jne     .line
        mov     rbx, [cur_rec]
        call    data_at
        mov     rdx, rax
        mov     rsi, [cur_lba]
        call    fp_update
        cmp     qword [pet_bad], 0
        je      .health
        mov     rsi, [cur_lba]
        mov     edi, F_PET
        call    finding
        jmp     .line
.failed:
        mov     rsi, [cur_lba]
        mov     edi, F_FAILED
        call    finding
        jmp     .line
.health:
        cmp     qword [hcode], 0
        je      .line
        mov     rsi, [cur_lba]
        mov     edi, F_HEALTH
        call    finding
        jmp     .line
.flush:
        mov     edi, 2                  ; the old driver's flush, on its own turn
        xor     esi, esi
        lea     rdx, [rbuf2]
        call    gen_xfer
        mov     edi, 18
        test    eax, eax
        jnz     fail
.line:
        mov     al, 'o'
        call    putc
        mov     rax, [idx]
        call    sp_hex
        mov     rbx, [cur_rec]
        mov     eax, [rbx]
        call    sp_hex
        mov     rax, [cur_lba]
        call    sp_hex
        mov     rax, [pcode]
        call    sp_hex
        mov     rax, [hcode]
        call    sp_hex
        call    newline
        inc     qword [idx]
        jmp     .rec
.bad:
        mov     edi, 19
        jmp     fail
.done:
        ret

sp_hex:
        push    rax
        mov     al, ' '
        call    putc
        pop     rax
        jmp     puthex

; find_ahci - bus 0's first function of class 01:06:01: memory and bus
; master on, its ABAR, AHCI mode, interrupts off.
find_ahci:
        xor     ebx, ebx
.scan:
        mov     edi, ebx
        mov     esi, 8
        call    svc_pci_read32
        shr     eax, 8
        cmp     eax, AHCI_CLASS
        je      .found
        add     ebx, 0x100
        cmp     ebx, 0x10000
        jb      .scan
        mov     eax, 1
        ret
.found:
        mov     [ahci_bdf], ebx
        mov     edi, ebx
        mov     esi, 4
        call    svc_pci_read32
        and     eax, 0xFFFF
        or      eax, 0x406
        mov     edx, eax
        mov     edi, ebx
        mov     esi, 4
        call    pci_write
        mov     edi, [ahci_bdf]
        mov     esi, 0x24
        call    svc_pci_read32
        and     eax, 0xFFFFFFF0
        mov     [ahci_abar], rax
        mov     rdi, rax
        mov     eax, [rdi + HBA_GHC]
        or      eax, GHC_AE
        and     eax, ~GHC_IE
        mov     [rdi + HBA_GHC], eax
        xor     eax, eax
        ret

pci_write:
        push    rdx
        mov     eax, edi
        and     eax, 0x00FFFF00
        or      eax, 0x80000000
        mov     ecx, esi
        and     ecx, 0xFC
        or      eax, ecx
        mov     dx, 0xCF8
        out     dx, eax
        pop     rax
        mov     dx, 0xCFC
        out     dx, eax
        ret

; ------------------------------------------- the old driver's harness ---
gen_open_guarded:
        mov     [harness_rsp], rsp
        call    ahci_port_open
        xor     eax, eax
        ret

identify_guarded:
        mov     [harness_rsp], rsp
        call    ahci_identify
        xor     eax, eax
        ret

; gen_xfer(op EDI, lba RSI, buf RDX) - a code, 0 to 5: ahci_rw, or
; ahci_cmd's FLUSH CACHE EXT as the seed sends it.
gen_xfer:
        mov     [harness_rsp], rsp
        cmp     edi, 2
        je      .flush
        mov     rax, rsi
        shr     rax, 32
        jnz     .beyond
        mov     eax, edi
        mov     ebx, esi
        mov     rdi, rdx
        call    ahci_rw
        xor     eax, eax
        ret
.flush:
        mov     al, 0xEA
        xor     ebx, ebx
        xor     edx, edx
        lea     rdi, [flush_buf]
        call    ahci_cmd
        xor     eax, eax
        ret
.beyond:
        mov     eax, 1
        ret

; serial_err - the old driver's stop, turned into a code (1 beyond the
; disk, 2 the port would not stop or start, 3 timeout, 4 device error, 5
; anything else), back to the harness entry's caller.
serial_err:
        mov     eax, 1
        lea     rdx, [err_disk_beyond]
        cmp     rsi, rdx
        je      .out
        mov     eax, 2
        lea     rdx, [err_ahci_stop]
        cmp     rsi, rdx
        je      .out
        mov     eax, 3
        lea     rdx, [err_disk_timeout]
        cmp     rsi, rdx
        je      .out
        mov     eax, 4
        lea     rdx, [err_disk_failed]
        cmp     rsi, rdx
        je      .out
        mov     eax, 5
.out:
        mov     rsp, [harness_rsp]
        ret

; molt_breath as stage8/loader.asm has it, with the TCO never armed here.
molt_breath:
        mov     dword [in_wait], 1
        inc     qword [heartbeat]
        ret

%include "olddriver.inc"

; ------------------------------------------------------------- services ---
; ABI 3's table for the disk slot: the sector count at 64, zero at 72;
; pci_write32 refuses (as in shadow); serial_line at most 8 lines a boot.
svc_build:
        lea     rdi, [svc]
        mov     dword [rdi], 3
        mov     dword [rdi + 4], 80
        lea     rax, [svc_pci_read32]
        mov     [rdi + 8], rax
        lea     rax, [svc_pci_write32]
        mov     [rdi + 16], rax
        lea     rax, [svc_map_mmio]
        mov     [rdi + 24], rax
        lea     rax, [svc_dma_pages]
        mov     [rdi + 32], rax
        lea     rax, [svc_ticks_ms]
        mov     [rdi + 40], rax
        lea     rax, [svc_pit_wait]
        mov     [rdi + 48], rax
        lea     rax, [svc_serial_line]
        mov     [rdi + 56], rax
        mov     qword [rdi + 64], 0
        mov     qword [rdi + 72], 0
        ret

svc_pci_read32:
        mov     eax, edi
        and     eax, 0x00FFFF00
        or      eax, 0x80000000
        mov     edx, esi
        and     edx, 0xFC
        or      eax, edx
        mov     dx, 0xCF8
        out     dx, eax
        mov     dx, 0xCFC
        in      eax, dx
        ret

svc_pci_write32:
        xor     eax, eax
        ret

svc_map_mmio:
        mov     rax, rdi
        ret

svc_dma_pages:
        mov     rax, [pool_used]
        mov     edx, edi
        add     rdx, rax
        cmp     rdx, POOL_PAGES
        ja      .no
        test    edi, edi
        jz      .no
        mov     [pool_used], rdx
        shl     rax, 12
        lea     rdx, [pool]
        add     rax, rdx
        ret
.no:
        xor     eax, eax
        ret

svc_ticks_ms:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        xor     edx, edx
        div     qword [tsc_per_ms]
        ret

svc_pit_wait:
        mov     ecx, edi
        test    ecx, ecx
        jz      .out
        cmp     ecx, 1000
        jbe     .go
        mov     ecx, 1000
.go:
        mov     ax, 1193
        push    rcx
        call    pit_wait
        pop     rcx
        dec     ecx
        jnz     .go
.out:
        xor     eax, eax
        ret

svc_serial_line:
        cmp     dword [serial_lines], 8
        jae     .none
        inc     dword [serial_lines]
        mov     r8, rdi
        mov     r9, rsi
        cmp     r9, 120
        jbe     .ok
        mov     r9d, 120
.ok:
        lea     rsi, [msg_part]
        call    puts
.c:
        test    r9, r9
        jz      .eol
        mov     al, [r8]
        cmp     al, 0x20
        jb      .q
        cmp     al, 0x7E
        jbe     .put
.q:     mov     al, '?'
.put:   call    putc
        inc     r8
        dec     r9
        jmp     .c
.eol:
        call    newline
.none:
        xor     eax, eax
        ret

; ------------------------------------------------------------- serial -----
serial_init:
        mov     dx, COM1 + 1
        xor     al, al
        out     dx, al
        mov     dx, COM1 + 3
        mov     al, 0x80
        out     dx, al
        mov     dx, COM1
        mov     al, 1
        out     dx, al
        mov     dx, COM1 + 1
        xor     al, al
        out     dx, al
        mov     dx, COM1 + 3
        mov     al, 3
        out     dx, al
        ret

putc:
        push    rax
        mov     dx, COM1 + 5
.w:     in      al, dx
        test    al, 0x20
        jz      .w
        pop     rax
        mov     dx, COM1
        out     dx, al
        ret

newline:
        mov     al, 10
        jmp     putc

puts:
.n:     lodsb
        test    al, al
        jz      .out
        call    putc
        jmp     .n
.out:   ret

puthex:
        mov     rsi, rax
        mov     ecx, 60
.skip:
        mov     rax, rsi
        shr     rax, cl
        test    al, 0x0F
        jnz     .digit
        sub     ecx, 4
        jnz     .skip
.digit:
        mov     rax, rsi
        shr     rax, cl
        and     eax, 0x0F
        lea     rdi, [hexdigits]
        mov     al, [rdi + rax]
        push    rcx
        call    putc
        pop     rcx
        sub     ecx, 4
        jns     .digit
        ret

hexdigits:      db      '0123456789abcdef'
msg_hello:      db      'rehearse: region ', 0
msg_port:       db      'port ', 0
msg_sectors:    db      ' sectors ', 0
msg_handover:   db      'handover ', 0
msg_part:       db      'part: ', 0
msg_fail:       db      'rehearse: fail ', 0
msg_done:       db      'rehearse: done ', 0
msg_exc:        db      'x ', 0
msg_sweep:      db      'sweep: ', 0
msg_reads:      db      'reads ', 0
msg_fps:        db      'fingerprints ', 0
msg_finding:    db      'finding ', 0
msg_reset_failed: db    'reset failed', 0
        align   8
f_words:        db      'none', 0, 0, 0, 0      ; F_* times 8
                db      'read', 0, 0, 0, 0
                db      'wrote', 0, 0, 0
                db      'failed', 0, 0
                db      'slow', 0, 0, 0, 0
                db      'health', 0, 0
                db      'pet', 0, 0, 0, 0, 0
err_disk_beyond:        db      'disk beyond', 0
err_ahci_stop:          db      'ahci stop', 0
err_disk_timeout:       db      'disk timeout', 0
err_disk_failed:        db      'disk failed', 0
err_sector_size:        db      'sector size', 0
err_disk_big:           db      'disk big', 0
        align   8
keylbas:        dq      0, 1, 2048, 34816

        align   FILE_ALIGN, db 0
text_size       equ     $ - text_start

; ===========================================================================
data_start:
part:           incbin  PART
part_len        equ     $ - part
        align   4096, db 0
script:         incbin  SCRIPT
        align   FILE_ALIGN, db 0
data_raw_size   equ     $ - data_start

absolute data_start + data_raw_size
svc:            resb    80
p_init:         resq    1
p_xfer:         resq    1
p_health:       resq    1
cur_rec:        resq    1
cur_lba:        resq    1
idx:            resq    1
j:              resq    1
chunk:          resq    1
base_lba:       resq    1
i64:            resq    1
pcode:          resq    1
hcode:          resq    1
reset_needed:   resq    1
pet_bad:        resq    1
nfind:          resq    1
f_what:         resq    1
f_lba:          resq    1
free_idx:       resq    1
fp_n:           resq    1
fp_src:         resq    1
u_lba:          resq    1
u_src:          resq    1
reads_ok:       resq    1
kidx:           resq    1
dab:            resq    1
t0:             resq    1
t1:             resq    1
t2:             resq    1
deadline:       resq    1
old_total:      resq    1
part_total:     resq    1
tsc_per_ms:     resq    1
harness_rsp:    resq    1
pool_used:      resq    1
pregs:          resq    1
fail_step:      resq    1
fail_code:      resq    1
exc_vec:        resq    1
exc_err:        resq    1
exc_rip:        resq    1
idtr:           resb    16
bit:            resd    1
serial_lines:   resd    1
ahci_bdf:       resd    1
ahci_pi:        resd    1
ahci_port:      resd    1
ahci_sectors:   resd    1
in_wait:        resd    1
tco_armed:      resd    1
                alignb  8
ahci_abar:      resq    1
ahci_port_regs: resq    1
heartbeat:      resq    1
t_disk:         resq    1
                alignb  4096
idt:            resb    4096
obs_page:       resb    4096
pml4:           resb    4096
pdpt:           resb    4096
pds:            resb    4096 * 4
ahci_clb:       resb    1024
ahci_fb:        resb    256
ahci_ct:        resb    256
                alignb  512
ahci_ident:     resb    512
rbuf:           resb    512
rbuf2:          resb    512
wbuf:           resb    512
kbuf:           resb    512
flush_buf:      resb    512
keycopy:        resb    2048
                alignb  4096
buf_a:          resb    CHUNK * 512
buf_b:          resb    CHUNK * 512
buf_c:          resb    CHUNK * 512
fplba:          resq    FP_MAX
fpcopy:         resb    FP_MAX * 512
                alignb  4096
pool:           resb    POOL_PAGES * 4096
region:         resb    REGION_SIZE
                resb    65536
stack_top:
bss_end:

data_virt_size  equ     bss_end - data_start
bss_size        equ     data_virt_size - data_raw_size
image_size      equ     data_start + ((data_virt_size + 0xFFF) & ~0xFFF)
