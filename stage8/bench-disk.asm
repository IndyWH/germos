; ============================================================================
; stage8/bench-disk.asm - ring 8d's disk bench, the guest's half
; (stage8/plan-8d.md, item 9; plans/parts/disk.md, "Measures").
;
; A small EFI of its own, on the twin's machine shape, with no path into the
; seed. It takes the firmware's boot, runs CLI, builds its own identity map
; and never returns. The ESP it boots from sits on virtio-blk, off AHCI
; (deviation 7); the scratch disk is alone on the ICH9 AHCI, on port PORT.
; Under QEMU's -icount shift=0,sleep=off, with stage8/bench-disk.c loaded.
;
; It runs the test load (LOAD, packed by stage8/bench-disk.py from the plan)
; through each driver's xfer, in disk.md's blocks:
;
;     N G C G C G C G C N
;
; N the null harness (an xfer that answers 0 at once), G the generic: the
; old driver, cut verbatim from stage8/loader.asm by bench-disk.py into
; olddriver.inc and assembled here between gen_cut_start and gen_cut_end,
; inside a harness that turns its ERR: stops into the codes 1 to 4 and
; answers 1 for an LBA of 2^32 or more; C the candidate, a disk part
; (stage8/PARTS.md, "Ring 8d: the disk"), a fresh copy in a zeroed region
; with a zeroed pool for each block. Each block calls its driver's init once.
;
; Every xfer is bracketed by marker NOPs; the plugin counts between them and
; splits off the wait. The guest computes nothing: it prints each command's
; code and each good read's bytes, and bench-disk.py does the arithmetic.
;
; Built by bench-disk.py, from its work folder, with:
;   nasm -f bin -I <work>/ -DPORT=<p> -DCANDIDATE='"c.bin"' -DLOAD='"load.dat"' \
;        stage8/bench-disk.asm -o bench.efi
; where <work>/olddriver.inc and <work>/consts.inc are the cut.
;
; The lines, on COM1, each ended by LF (numbers in hex):
;   bench: disk base <address of efi_main>
;   ahci <bdf> <abar>
;   port <p>
;   sectors <n>                  IDENTIFY's count, by the old driver
;   generic <bytes>              the old driver's cut as assembled here
;   load <commands>
;   B <i> <tag>                  block i, tag N, G or C
;   r <code> [<1,024 hex digits>]    a command's answer; a read that
;                                answered 0 adds the buffer's 512 bytes
;   pool <pages>                 the pool pages the block's driver took
;   bench: done
;   bench: fail <code>           the harness could not start
; ============================================================================

bits 64
default rel
org 0

%define IMAGE_BASE      0x0000000000400000
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000

%define COM1            0x3F8
%define DEBUG_EXIT      0xF4            ; isa-debug-exit
%define REGION_SIZE     65536
%define POOL_PAGES      16

%include "consts.inc"

; The markers: 0F 1F 80 <disp32>, disp32 = 0x8D00kkaa (stage8/bench-disk.c).
%define K_BEGIN 1
%define K_END   2
%define K_BLOCK 3
%define K_DONE  4
%define K_ABAR  5
%macro MARK 2
        db      0x0F, 0x1F, 0x80, %2, %1, 0x00, 0x8D
%endmacro

%ifndef PORT
%error "PORT, CANDIDATE and LOAD are given on the command line"
%endif

dos_header:
        db      'MZ'
        times   0x3C-($-$$) db 0
        dd      pe_header

pe_header:
        db      'PE', 0, 0
        dw      0x8664                  ; Machine
        dw      2                       ; NumberOfSections
        dd      0, 0, 0
        dw      opt_header_end - opt_header
        dw      0x022F                  ; RELOCS_STRIPPED, EXECUTABLE, ...

opt_header:
        dw      0x020B                  ; PE32+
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
        dw      10                      ; EFI application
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

        ; Our own identity map: 4 GB in 2 MB pages, no NX bit anywhere, so a
        ; part copied into the region below is executable.
        lea     rdi, [pml4]
        xor     eax, eax
        mov     ecx, 4096 * 6
        rep     stosb
        lea     rbx, [pdpt]
        lea     rax, [rbx + 3]
        lea     rcx, [pml4]
        mov     [rcx], rax
        lea     rsi, [pds]
        xor     edx, edx                ; which 1 GB
.pdpt:
        lea     rax, [rsi + 3]
        mov     [rbx + rdx * 8], rax
        mov     rax, rdx
        shl     rax, 30
        or      rax, 0x83               ; present, writable, 2 MB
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

        call    serial_init
        lea     rsi, [msg_hello]
        call    puts
        lea     rax, [efi_main]
        call    puthex
        call    newline

        call    svc_build
        call    find_ahci
        test    eax, eax
        jnz     fail
        lea     rsi, [msg_port]
        call    puts
        mov     eax, PORT
        call    puthex
        call    newline

        ; The old driver opens the port and identifies the disk: the sector
        ; count goes to the service table's offset 64.
        mov     eax, PORT
        call    gen_open_guarded
        test    eax, eax
        jnz     fail
        call    identify_guarded
        test    eax, eax
        jnz     fail
        mov     eax, [ahci_sectors]
        mov     [svc + 64], rax
        lea     rsi, [msg_sectors]
        call    puts
        mov     eax, [ahci_sectors]
        call    puthex
        call    newline
        lea     rsi, [msg_generic]
        call    puts
        mov     eax, gen_cut_end - gen_cut_start
        call    puthex
        call    newline
        lea     rsi, [msg_load]
        call    puts
        mov     eax, [load]
        call    puthex
        call    newline

        mov     dword [block], 0
        call    run_null
        call    run_gc
        call    run_gc
        call    run_gc
        call    run_gc
        call    run_null

        MARK    K_DONE, 0
        lea     rsi, [msg_done]
        call    puts
        call    newline
        mov     al, 0x31
        out     DEBUG_EXIT, al
.dead:
        hlt
        jmp     .dead

fail:
        push    rax
        lea     rsi, [msg_fail]
        call    puts
        pop     rax
        call    puthex
        call    newline
        mov     al, 0x30
        out     DEBUG_EXIT, al
.dead:
        hlt
        jmp     .dead

; find_ahci - bus 0's first function of class 01:06:01; memory, bus
; mastering, INTx off; the ABAR, read once between the K_ABAR marker and
; nothing else so the plugin learns it; GHC.AE set, GHC.IE clear.
; EAX = 0, or 1 if there is none.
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
        or      eax, 0x406              ; memory, bus master, INTx disabled
        mov     edx, eax
        mov     edi, ebx
        mov     esi, 4
        call    pci_write
        mov     edi, ebx
        mov     esi, 0x24
        call    svc_pci_read32
        and     eax, 0xFFFFFFF0
        mov     [ahci_abar], rax
        mov     rdi, rax
        MARK    K_ABAR, 0
        mov     eax, [rdi + 0]          ; CAP: the plugin takes this address as the ABAR
        mov     eax, [rdi + HBA_GHC]
        or      eax, GHC_AE
        and     eax, ~GHC_IE
        mov     [rdi + HBA_GHC], eax
        mov     eax, [rdi + HBA_PI]
        mov     [ahci_pi], eax
        lea     rsi, [msg_ahci]
        call    puts
        mov     eax, [ahci_bdf]
        call    puthex
        mov     al, ' '
        call    putc
        mov     rax, [ahci_abar]
        call    puthex
        call    newline
        xor     eax, eax
        ret

; pci_write - EDI = bdf, ESI = reg, EDX = value. The harness's own; the
; part's pci_write32 refuses.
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

; ------------------------------------------------------------ the blocks ---
run_gc:
        call    run_generic
        call    run_candidate
        ret

run_null:
        MARK    K_BLOCK, 'N'
        lea     rax, [null_xfer]
        mov     [cur_xfer], rax
        mov     qword [cur_init], 0
        mov     byte [cur_tag], 'N'
        jmp     run_block

run_generic:
        MARK    K_BLOCK, 'G'
        lea     rax, [gen_xfer]
        mov     [cur_xfer], rax
        lea     rax, [gen_init]
        mov     [cur_init], rax
        mov     qword [pool_used], 0
        mov     byte [cur_tag], 'G'
        jmp     run_block

run_candidate:
        MARK    K_BLOCK, 'C'
        call    place
        mov     byte [cur_tag], 'C'
        jmp     run_block

; place - a fresh copy of the candidate in the zeroed region, a zeroed pool,
; and cur_init / cur_xfer from its header.
place:
        lea     rdi, [region]
        mov     ecx, REGION_SIZE
        xor     eax, eax
        rep     stosb
        lea     rdi, [pool]
        mov     ecx, POOL_PAGES * 4096
        rep     stosb
        mov     qword [pool_used], 0
        lea     rsi, [candidate]
        lea     rdi, [region]
        mov     ecx, candidate_len
        rep     movsb
        lea     rdi, [region]
        mov     eax, [rdi + 20]         ; init's offset
        add     rax, rdi
        mov     [cur_init], rax
        mov     eax, [rdi + 24]         ; xfer's offset
        add     rax, rdi
        mov     [cur_xfer], rax
        ret

; run_block - cur_tag, cur_init (0 for none) and cur_xfer set. Everything is
; kept in memory: nothing but RSP survives a call into a driver.
run_block:
        lea     rsi, [msg_block]
        call    puts
        mov     eax, [block]
        call    puthex
        mov     al, ' '
        call    putc
        mov     al, [cur_tag]
        call    putc
        call    newline
        inc     dword [block]
        mov     rax, [cur_init]
        test    rax, rax
        jz      .noinit
        lea     rdi, [svc]
        mov     esi, PORT
        call    rax
.noinit:
        mov     qword [idx], 0
.loop:
        mov     rax, [idx]
        mov     ecx, [load]
        cmp     rax, rcx
        jae     .out
        shl     rax, 4
        lea     rbx, [load + 16]
        add     rbx, rax
        mov     [cur_rec], rbx
        mov     eax, [rbx]
        cmp     eax, 1
        je      .write
        ; A read, a flush or anything else: the read buffer, filled with 0xCC
        ; so a read that moves nothing shows.
        lea     rdi, [rbuf]
        mov     ecx, 512
        mov     al, 0xCC
        rep     stosb
        lea     rax, [rbuf]
        jmp     .have_buf
.write:
        ; A write: its 512 bytes copied into the write buffer, so a driver
        ; that writes into its buffer cannot change a later block's data.
        mov     eax, [rbx + 4]
        shl     rax, 9
        lea     rsi, [load]
        add     rsi, rax
        mov     eax, [load + 8]
        add     rsi, rax
        lea     rdi, [wbuf]
        mov     ecx, 512
        rep     movsb
        lea     rax, [wbuf]
.have_buf:
        mov     [cur_buf], rax
        mov     rbx, [cur_rec]
        mov     edi, [rbx]
        mov     rsi, [rbx + 8]
        mov     rdx, [cur_buf]
        lea     rcx, [svc]
        MARK    K_BEGIN, 0
        call    [cur_xfer]
        MARK    K_END, 0
        mov     [code], rax
        mov     al, 'r'
        call    putc
        mov     al, ' '
        call    putc
        mov     rax, [code]
        call    puthex
        mov     rbx, [cur_rec]
        cmp     dword [rbx], 0
        jne     .eol
        cmp     qword [code], 0
        jne     .eol
        mov     al, ' '
        call    putc
        lea     rsi, [rbuf]
        call    dump512
.eol:
        call    newline
        inc     qword [idx]
        jmp     .loop
.out:
        lea     rsi, [msg_pool]
        call    puts
        mov     rax, [pool_used]
        call    puthex
        call    newline
        ret

; The null harness: an xfer that answers 0 at once.
null_xfer:
        xor     eax, eax
        ret

; ------------------------------------------- the old driver's harness ---
; gen_init(svc, port): the old driver's port open. gen_xfer(op, lba, buf,
; svc): ahci_rw, or ahci_cmd's FLUSH CACHE EXT as the seed calls it. Their
; ERR: stops come back through serial_err as codes 1 to 5 (1 beyond the
; disk, 2 the port would not stop or start, 3 timeout, 4 device error, 5
; anything else).
gen_init:
        mov     [harness_rsp], rsp
        mov     eax, esi
        call    ahci_port_open
        xor     eax, eax
        ret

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

gen_xfer:
        mov     [harness_rsp], rsp
        cmp     edi, 2
        je      .flush
        ja      .bad
        mov     rax, rsi
        shr     rax, 32
        jnz     .beyond                 ; the old driver's EBX cannot name it
        mov     eax, edi
        mov     ebx, esi
        mov     rdi, rdx
        call    ahci_rw
        xor     eax, eax
        ret
.flush:
        mov     al, 0xEA                ; FLUSH CACHE EXT, as stage8.asm sends it
        xor     ebx, ebx
        xor     edx, edx
        lea     rdi, [flush_buf]
        call    ahci_cmd
        xor     eax, eax
        ret
.beyond:
        mov     eax, 1
        ret
.bad:
        mov     eax, 5
        ret

; serial_err - the old driver's stop, turned into a code: RSI names the
; message; back to the harness entry's caller through the saved RSP.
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
        cmp     dword [tco_armed], 0
        jne     .never
        ret
.never:
        ret

; The generic: the old driver, cut verbatim. Its size is the generic's B.
gen_cut_start:
%include "olddriver.inc"
gen_cut_end:

; ------------------------------------------------------------- services ---
; ABI 3's table for the disk slot (stage8/PARTS.md, ring 8d): the disk's
; sector count at offset 64, zero at 72. The services keep RBX, RBP and
; R12-R15.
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

; pci_write32 refuses everything, as in shadow.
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
        mov     ecx, 1000000            ; -icount shift=0: one ns an instruction
        div     rcx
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
        call    pit_wait
        dec     ecx
        jnz     .go
.out:
        xor     eax, eax
        ret

; serial_line - at most 8 lines a boot, as the disk slot's table says.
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
        out     dx, al                  ; no interrupts
        mov     dx, COM1 + 3
        mov     al, 0x80
        out     dx, al                  ; DLAB
        mov     dx, COM1
        mov     al, 1
        out     dx, al                  ; 115200
        mov     dx, COM1 + 1
        xor     al, al
        out     dx, al
        mov     dx, COM1 + 3
        mov     al, 3
        out     dx, al                  ; 8N1
        ret

; putc - AL; preserves everything but RAX and RDX.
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

; puts - RSI = a NUL-terminated string.
puts:
.n:     lodsb
        test    al, al
        jz      .out
        call    putc
        jmp     .n
.out:   ret

; puthex - RAX in hex, no leading zeros; clobbers RAX, RCX, RDX, RSI, RDI.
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

; dump512 - RSI = 512 bytes, as 1,024 hex digits.
dump512:
        mov     r8, rsi
        mov     r9d, 512
        lea     r10, [hexdigits]
.b:
        movzx   eax, byte [r8]
        shr     eax, 4
        mov     al, [r10 + rax]
        call    putc
        movzx   eax, byte [r8]
        and     eax, 0x0F
        mov     al, [r10 + rax]
        call    putc
        inc     r8
        dec     r9d
        jnz     .b
        ret

hexdigits:      db      '0123456789abcdef'
msg_hello:      db      'bench: disk base ', 0
msg_ahci:       db      'ahci ', 0
msg_port:       db      'port ', 0
msg_sectors:    db      'sectors ', 0
msg_generic:    db      'generic ', 0
msg_load:       db      'load ', 0
msg_block:      db      'B ', 0
msg_pool:       db      'pool ', 0
msg_part:       db      'part: ', 0
msg_done:       db      'bench: done', 0
msg_fail:       db      'bench: fail ', 0
err_disk_beyond:        db      'disk beyond', 0
err_ahci_stop:          db      'ahci stop', 0
err_disk_timeout:       db      'disk timeout', 0
err_disk_failed:        db      'disk failed', 0
err_sector_size:        db      'sector size', 0
err_disk_big:           db      'disk big', 0

        align   FILE_ALIGN, db 0
text_size       equ     $ - text_start

; ===========================================================================
; The load, packed by bench-disk.py: u32 commands, u32 writes, u32 the data's
; offset, u32 0; then for each command u32 op, u32 its write's index, u64
; the LBA; then from the data's offset each write's 512 bytes.
data_start:
candidate:      incbin  CANDIDATE
candidate_len   equ     $ - candidate
        align   4096, db 0
load:           incbin  LOAD
        align   FILE_ALIGN, db 0
data_raw_size   equ     $ - data_start

absolute data_start + data_raw_size
svc:            resb    80
cur_xfer:       resq    1
cur_init:       resq    1
cur_rec:        resq    1
cur_buf:        resq    1
cur_tag:        resq    1
idx:            resq    1
code:           resq    1
harness_rsp:    resq    1
pool_used:      resq    1
block:          resd    1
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
wbuf:           resb    512
flush_buf:      resb    512
                alignb  4096
pool:           resb    POOL_PAGES * 4096
region:         resb    REGION_SIZE
                resb    65536
stack_top:
bss_end:

data_virt_size  equ     bss_end - data_start
bss_size        equ     data_virt_size - data_raw_size
image_size      equ     data_start + ((data_virt_size + 0xFFF) & ~0xFFF)
