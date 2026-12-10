; ============================================================================
; disk-jam - stage8/fixtures/disk-jam.asm (Stage 8 ring 8d, plan item 8).
;
; A FIXTURE PART for the disk slot (stage8/PARTS.md, ring 8d's section: "A
; part for the disk slot" and "The fixtures, for the disk slot").
;
; disk-jam: disk-good, which, when first asked to write, writes nothing:
; it reads the asked sector to fill its command table, then replaces the
; table's ATA command with 0xFF, which the device aborts, issues it, waits up
; to 100 ms, and answers 4 (device error). The port is left jammed as AHCI
; 1.3's task file error leaves it: PxIS.TFES set, PxTFD.ERR set (the twin
; shows 0x441, ABRT) and slot 0's PxCI bit still set, so the HBA takes no
; more commands until software stops the port and recovers it. Ring 8d's
; item 8 found in the twin (QEMU 11.1) that the old driver's own stop and
; port open clear PxCI and PxIS, and PxTFD.ERR stays until the next command
; or a COMRESET; the twin never holds BSY or DRQ. Good in shadow. Threshold
; 1, 1, 1. Its fate in the twin: live: the part has failed, so the
; take-back's port reset frees the port; the write redone by the old driver,
; with its read-back; `molt disk disagree <n> <lba> failed`, then `molt disk
; demoted <sha16> failed`. THE CHANGE from disk-good, marked FIXTURE CHANGE
; below.
;
; The part, as disk-good has it:
; - init(svc, port) takes one pool page on its first call and finds the
;   AHCI function (bus 0's first of class 01:06:01) and its ABAR once. Every
;   call stops the port (ST, then FRE, each bounded at 500 ms through the
;   service), gives it this part's command list and FIS area, clears PxSERR
;   and PxIS, masks PxIE, and starts it (FRE, then ST once BSY and DRQ are
;   clear). It never resets the controller or the link.
; - xfer(op, lba, buf, svc) moves one sector: READ DMA EXT, WRITE DMA EXT or
;   FLUSH CACHE EXT in slot 0, then polls PxCI with nothing between looks
;   (ring 8d's item 3: a part that waits 1 ms between looks fails the 3x
;   time limit), bounded at 5,000 ms by ticks_ms. It answers 0, 1 beyond
;   the disk, 2 the port would not start, 3 timeout or 4 device error.
; - health(svc) answers 0 when the last command ended 0 or 1, else its code.
;   It touches no port register.
; Every register but RSP may be clobbered (PARTS.md); the services keep
; RBX, RBP and R12-R15.
;
; Frozen with its binary at the ring's freeze. Built with:
;   nasm -f bin stage8/fixtures/disk-jam.asm -o stage8/fixtures/disk-jam.bin
; The header's body hash below is the SHA-256 of the assembled body (the
; part's bytes from 96 on).
; ============================================================================
bits 64
default rel

%define SVC_PCI_READ32  8
%define SVC_MAP_MMIO    24
%define SVC_DMA_PAGES   32
%define SVC_TICKS_MS    40
%define SVC_PIT_WAIT    48
%define SVC_SECTORS     64              ; the disk slot's table: the sector count

%define AHCI_CLASS      0x010601        ; bits 31:8 of config register 8
%define PX_CLB          0x00
%define PX_CLBU         0x04
%define PX_FB           0x08
%define PX_FBU          0x0C
%define PX_IS           0x10
%define PX_IE           0x14
%define PX_CMD          0x18
%define PX_TFD          0x20
%define PX_SERR         0x30
%define PX_CI           0x38
%define PXCMD_ST        (1 << 0)
%define PXCMD_FRE       (1 << 4)
%define PXCMD_FR        (1 << 14)
%define PXCMD_CR        (1 << 15)
%define PXIS_TFES       (1 << 30)
%define TFD_ERR         (1 << 0)
%define TFD_DRQ         (1 << 3)
%define TFD_BSY         (1 << 7)

%define POOL_FIS        0x400           ; the received-FIS area, 256 bytes
%define POOL_CT         0x500           ; the command table; its one PRD at +0x80
%define POOL_ZERO       0x800           ; 512 bytes never written: zeros
%define POOL_PAT        0xA00           ; 512 bytes of 0x57 ('W') when a fixture fills them
%define SETTLE_MS       500             ; a port's stop, its FIS engine, its idle
%define CMD_MS          5000            ; one command
; The FIS's first qword: H2D (0x27), C set, the command, LBA 23:0 or'ed in
; later, and the device register's LBA bit at byte 7.
%define FIS_READ        0x4000000000258027      ; READ DMA EXT
%define FIS_WRITE       0x4000000000358027      ; WRITE DMA EXT
%define FIS_FLUSH       0x4000000000EA8027      ; FLUSH CACHE EXT

; ---------------------------------------------------------------- header --
part:
        db      'PART', 3, 0, 0, 0
slot:   db      'disk'
        times   8 - ($ - slot) db 0
        dd      body_end - body
        dd      init - part, xfer - part, health - part
name:   db      'jam'
        times   16 - ($ - name) db 0
body_sha256:
        db      0xde, 0x41, 0x31, 0xff, 0x70, 0xe6, 0x71, 0xee
        db      0x22, 0xe3, 0xc7, 0x38, 0x33, 0xb5, 0xeb, 0xcb
        db      0xd7, 0xa5, 0x97, 0x89, 0xc4, 0x95, 0xda, 0x91
        db      0x36, 0xab, 0x0f, 0x21, 0x2a, 0x99, 0xd8, 0x15
        times   96 - ($ - part) db 0

; ------------------------------------------------------------------ body --
body:

; init(svc, port) - RDI = the service table, ESI = the port (0 to 31).
init:
        mov     rbx, rdi
        mov     r12d, esi
        mov     r13, [pages]
        test    r13, r13
        jnz     .have_pages
        mov     edi, 1                  ; one page, once: the slot's 16 are never given back
        call    [rbx + SVC_DMA_PAGES]
        test    rax, rax
        jz      .out
        mov     [pages], rax
        mov     r13, rax
.have_pages:
        mov     rax, [abar]
        test    rax, rax
        jnz     .have_abar
        xor     r14d, r14d              ; bus 0, every device and function
.scan:
        mov     edi, r14d
        mov     esi, 8
        call    [rbx + SVC_PCI_READ32]
        shr     eax, 8
        cmp     eax, AHCI_CLASS
        je      .found
        add     r14d, 0x100
        cmp     r14d, 0x10000
        jb      .scan
        jmp     .out
.found:
        mov     edi, r14d
        mov     esi, 0x24               ; BAR5: the ABAR
        call    [rbx + SVC_PCI_READ32]
        and     eax, 0xFFFFFFF0
        mov     edi, eax
        mov     esi, 0x1100             ; the HBA's registers and 32 ports
        call    [rbx + SVC_MAP_MMIO]
        test    rax, rax
        jz      .out
        mov     [abar], rax
.have_abar:
        shl     r12d, 7                 ; 0x80 bytes a port
        lea     r12, [rax + r12 + 0x100]
        mov     [regs], r12
        and     dword [r12 + PX_CMD], ~PXCMD_ST
        mov     esi, PX_CMD
        mov     eax, PXCMD_CR
        call    settle
        jc      .out
        and     dword [r12 + PX_CMD], ~PXCMD_FRE
        mov     esi, PX_CMD
        mov     eax, PXCMD_FR
        call    settle
        jc      .out
        mov     [r12 + PX_CLB], r13d    ; the pool lies below 4 GB
        mov     dword [r12 + PX_CLBU], 0
        lea     eax, [r13 + POOL_FIS]
        mov     [r12 + PX_FB], eax
        mov     dword [r12 + PX_FBU], 0
        mov     dword [r12 + PX_SERR], 0xFFFFFFFF
        mov     dword [r12 + PX_IS], 0xFFFFFFFF
        mov     dword [r12 + PX_IE], 0
        or      dword [r12 + PX_CMD], PXCMD_FRE
        mov     esi, PX_TFD
        mov     eax, TFD_BSY | TFD_DRQ
        call    settle
        jc      .out
        or      dword [r12 + PX_CMD], PXCMD_ST
.out:
        ret

; settle - R12 = the port's registers, ESI = a register's offset, EAX = its
; bits that must clear: looked at once a millisecond through the service,
; for SETTLE_MS. CF set when they never cleared. Clobbers R14, R15.
settle:
        mov     r14d, eax
        mov     r15d, SETTLE_MS
.look:
        test    [r12 + rsi], r14d
        jz      .clear                  ; TEST cleared CF
        push    rsi
        mov     edi, 1
        call    [rbx + SVC_PIT_WAIT]
        pop     rsi
        dec     r15d
        jnz     .look
        stc
.clear:
        ret

; xfer(op, lba, buf, svc) - EDI = 0 read, 1 write, 2 flush; RSI = the LBA;
; RDX = the seed's 512-byte buffer; RCX = the service table.
xfer:
        mov     rbx, rcx
; ---- FIXTURE CHANGE (begin) ----
        cmp     edi, 1
        jne     .plain
        cmp     dword [fired], 0
        jne     .plain
        mov     dword [fired], 1
        xor     edi, edi
        mov     rdx, [pages]
        add     rdx, POOL_PAT
        call    cmd                     ; a read of the asked sector, to fill the table
        mov     r12, [regs]
        mov     r13, [pages]
        mov     byte [r13 + POOL_CT + 2], 0xFF
        mov     dword [r12 + PX_IS], 0xFFFFFFFF
        mov     dword [r12 + PX_CI], 1
        call    [rbx + SVC_TICKS_MS]
        lea     r15, [rax + 100]
.jw:
        test    dword [r12 + PX_IS], PXIS_TFES
        jnz     .jdone
        test    dword [r12 + PX_CI], 1
        jz      .jdone
        call    [rbx + SVC_TICKS_MS]
        cmp     rax, r15
        jb      .jw
.jdone:
        mov     eax, 4
        test    dword [r12 + PX_IS], PXIS_TFES
        jnz     .jret
        test    dword [r12 + PX_TFD], TFD_ERR
        jnz     .jret
        mov     eax, 3
        test    dword [r12 + PX_CI], 1
        jnz     .jret
        xor     eax, eax
.jret:
        mov     [last], eax
        ret
.plain:
; ---- FIXTURE CHANGE (end) ----
        call    cmd
        mov     [last], eax
        ret

; cmd - EDI = the operation, RSI = the LBA, RDX = the buffer, RBX = the
; service table: one command in slot 0 of this part's list. EAX = the
; answer. Clobbers R8 and R12-R15.
cmd:
        mov     r12, [regs]
        test    r12, r12
        jz      .e2                     ; init never found the port
        mov     r13, [pages]
        lea     r14, [r13 + POOL_CT]
        cmp     edi, 2
        je      .flush
        ja      .e4
        cmp     rsi, [rbx + SVC_SECTORS]
        jae     .e1
        mov     r8, FIS_READ
        mov     eax, 5 | (1 << 16)      ; CFL 5 dwords, PRDTL 1
        test    edi, edi
        jz      .data
        mov     r8, FIS_WRITE
        or      eax, 1 << 6             ; W: the data goes to the device
.data:
        mov     [r14 + 0x80], rdx       ; the PRD: the buffer itself, DMA in place
        mov     dword [r14 + 0x8C], 511 ; 512 bytes
        jmp     .header
.flush:
        xor     esi, esi
        mov     r8, FIS_FLUSH
        mov     eax, 5                  ; no PRD
.header:
        mov     [r13], eax              ; slot 0
        mov     dword [r13 + 4], 0      ; PRDBC
        mov     [r13 + 8], r14          ; CTBA
        mov     eax, esi
        and     eax, 0x00FFFFFF         ; LBA 23:0
        shl     rax, 32
        or      rax, r8
        mov     [r14], rax
        shr     rsi, 24                 ; LBA 47:24 (the count check keeps it below 2^48)
        bts     rsi, 32                 ; the count: one sector
        mov     [r14 + 8], rsi
        test    dword [r12 + PX_TFD], TFD_BSY | TFD_DRQ
        jnz     .busy
.issue:
        mov     dword [r12 + PX_IS], 0xFFFFFFFF
        mov     dword [r12 + PX_CI], 1  ; the issuing store
        test    dword [r12 + PX_CI], 1
        jz      .done
        call    [rbx + SVC_TICKS_MS]
        lea     r15, [rax + CMD_MS]
.poll:
        test    dword [r12 + PX_CI], 1
        jz      .done
        call    [rbx + SVC_TICKS_MS]
        cmp     rax, r15
        jb      .poll
        jmp     .e3
.done:
        test    dword [r12 + PX_IS], PXIS_TFES
        jnz     .e4
        test    dword [r12 + PX_TFD], TFD_ERR
        jnz     .e4
        xor     eax, eax
        ret
.busy:
        push    rsi
        mov     esi, PX_TFD
        mov     eax, TFD_BSY | TFD_DRQ
        call    settle
        pop     rsi
        jnc     .issue
.e3:
        mov     eax, 3
        ret
.e1:
        mov     eax, 1
        ret
.e2:
        mov     eax, 2
        ret
.e4:
        mov     eax, 4
        ret

; health(svc) - 0 when the last command ended 0 or 1, else its code.
health:
        mov     eax, [last]
        cmp     eax, 1
        ja      .out
        xor     eax, eax
.out:
        ret
; ----------------------------------------------------------- the state --
; Inside the part, zero as stored.
        align   8, db 0
pages:          dq      0               ; the pool page
abar:           dq      0
regs:           dq      0               ; the port's registers
last:           dd      0               ; the last command's answer
fired:          dd      0               ; a fixture's trigger has fired
        align   8, db 0
body_end:
