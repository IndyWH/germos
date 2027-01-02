; ============================================================================
; stage9/fixtures/badseed9b.asm - ring 9b item 5: the seed gate's bad seeds
; (stage9/test-seeds.md says how each test seed is made and what it shows).
;
; One source, five binaries, each a small PE32+ EFI application that the
; chooser is given as a try, a good place or the file. Assembled with exactly
; one of:
;
;   -D HANG1  "badseed: hang1", then a loop for ever, before anything a seed's
;             loader does at its step 1: only the chooser's watchdog, armed at
;             100 (HANDS.md 8.5), can end it (about 120 s in the twin).
;   -D HANG6  "badseed: hang6", then what the seed's loader does to the TCO at
;             its step 1 (halt) and at its step 6 (tco_arm, with 25), the line
;             "badseed: armed", then a loop for ever: the seed's own watchdog
;             ends it (about 30 s in the twin). No TCO: "badseed: no tco".
;   -D FAULT  "badseed: fault", then an IDT of limit 0 and int3: a triple
;             fault, which resets the machine at once.
;   -D RANGE  never meant to run: its header says relocations stripped,
;             ImageBase 0x10000 and SizeOfImage 0xFFFE0000, a range over every
;             page below 4 GiB, the chooser's own included (HANDS.md 8.6). If it
;             ever runs it says "badseed: range ran" and returns EFI_LOAD_ERROR.
;   -D RETURN "badseed: return", then it returns EFI_SUCCESS to the chooser:
;             a StartImage that returns (HANDS.md 8.2, ruling 88), which the
;             chooser must take as a refused load all the same.
;
; Like stage9/fixtures/standin9b.asm, all but RANGE carry no relocations and
; no absolute address (default rel) and are not marked relocations-stripped.
; COM1 is set up as the seed sets it up (divisor 1, 8N1, FIFO 0xC7, MCR 0x03).
;
; Built by the checker at every run, no binary committed, for KIND in HANG1
; HANG6 FAULT RANGE RETURN (kind in lower case):
;   nasm -f bin -D KIND stage9/fixtures/badseed9b.asm
;        -o stage9/out/checkseed/fixtures/badseed9b-kind.bin
; ============================================================================

bits 64
default rel
org 0                           ; file offsets == RVAs

%ifdef RANGE
%define IMAGE_BASE      0x0000000000010000
%define CHARACTERISTICS 0x0023  ; RELOCS_STRIPPED | EXECUTABLE_IMAGE | LARGE_ADDRESS_AWARE
%else
%define IMAGE_BASE      0x0000000020000000
%define CHARACTERISTICS 0x0022  ; EXECUTABLE_IMAGE | LARGE_ADDRESS_AWARE
%endif
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000

%define COM1            0x3F8
%define LPC_CFG         0x8000F800      ; PCI 00:1f.0, the config space's enable bit set
%define TCO_TMR_VALUE   25              ; the seed's tco_arm

dos_header:
        db      'MZ'
        times   0x3C-($-$$) db 0
        dd      pe_header

pe_header:
        db      'PE', 0, 0
        dw      0x8664                  ; Machine: x86-64
        dw      2                       ; NumberOfSections
        dd      0, 0, 0
        dw      opt_header_end - opt_header
        dw      CHARACTERISTICS

opt_header:
        dw      0x020B                  ; PE32+
        db      0, 0
        dd      text_size
        dd      data_raw_size
        dd      0
        dd      efi_main                ; AddressOfEntryPoint
        dd      text_start              ; BaseOfCode
        dq      IMAGE_BASE
        dd      SECT_ALIGN
        dd      FILE_ALIGN
        dw      0, 0, 0, 0, 0, 0
        dd      0
%ifdef RANGE
        dd      0xFFFE0000              ; SizeOfImage: every page from 0x10000 to 0xFFFF0000
%else
        dd      image_size
%endif
        dd      headers_size
        dd      0
        dw      10                      ; Subsystem: EFI application
        dw      0
        dq      0x10000, 0x10000, 0x10000, 0x10000
        dd      0
        dd      16
        times   16 dq 0                 ; no data directory
opt_header_end:

section_table:
        db      '.text', 0, 0, 0
        dd      text_size, text_start, text_size, text_start
        dd      0, 0
        dw      0, 0
        dd      0x60000020              ; CODE | EXECUTE | READ
        db      '.data', 0, 0, 0
        dd      data_virt_size, data_start, data_raw_size, data_start
        dd      0, 0
        dw      0, 0
        dd      0xC0000040              ; INITIALIZED_DATA | READ | WRITE

        align   FILE_ALIGN, db 0
headers_size    equ     $ - $$

; ===========================================================================
text_start:

efi_main:
        sub     rsp, 0x28
        cld
        call    serial_init
        lea     rsi, [msg_kind]
        call    serial_puts
%ifdef HANG1
.forever:
        pause
        jmp     .forever
%endif
%ifdef HANG6
        ; the loader's tco_find: PMBASE (config 0x40), TCOBASE, RCBA (config 0xF0)
        mov     eax, LPC_CFG
        call    cfg_read
        cmp     ax, 0x8086
        jne     .no_tco
        mov     eax, LPC_CFG + 0x40
        call    cfg_read
        and     eax, 0xFF80
        jz      .no_tco
        mov     r12d, eax               ; PMBASE
        lea     r13d, [eax + 0x60]      ; TCOBASE
        mov     eax, LPC_CFG + 0xF0
        call    cfg_read
        xor     r14d, r14d
        test    eax, 1
        jz      .have_rcba
        and     eax, 0xFFFFC000
        mov     r14d, eax               ; RCBA (identity-mapped under boot services)
.have_rcba:
        call    tco_halt                ; the loader's step 1
        ; the loader's step 6: tco_arm with 25
        call    tco_halt
        test    r14d, r14d
        jz      .armed_or_not
        mov     edi, r14d
        add     edi, 0x3410             ; GCS: NO_REBOOT is bit 5
        mov     eax, [rdi]
        and     eax, ~0x20
        mov     [rdi], eax
        lea     edx, [r12d + 0x30]      ; SMI_EN: TCO_EN is bit 13
        in      eax, dx
        and     eax, ~0x2000
        out     dx, eax
        lea     edx, [r13d + 0x12]      ; TCO_TMR
        mov     ax, TCO_TMR_VALUE
        out     dx, ax
        lea     edx, [r13d + 0x04]      ; TCO1_STS: TIMEOUT
        mov     ax, 0x0008
        out     dx, ax
        lea     edx, [r13d + 0x06]      ; TCO2_STS: SECOND_TO_STS, then BOOT_STS
        mov     ax, 0x0002
        out     dx, ax
        mov     ax, 0x0004
        out     dx, ax
        lea     edx, [r13d + 0x00]      ; TCO_RLD
        mov     ax, 1
        out     dx, ax
        lea     edx, [r13d + 0x08]      ; TCO1_CNT: TCO_TMR_HLT and NMI_NOW clear
        in      ax, dx
        and     ax, 0xF6FF
        out     dx, ax
.armed_or_not:
        lea     rsi, [msg_armed]
        call    serial_puts
.forever:
        pause
        jmp     .forever
.no_tco:
        lea     rsi, [msg_no_tco]
        call    serial_puts
.forever2:
        pause
        jmp     .forever2

; tco_halt - TCO1_CNT (R13D + 8): bit 11 set, bit 8 written as 0.
tco_halt:
        lea     edx, [r13d + 0x08]
        in      ax, dx
        and     ax, 0xFEFF
        or      ax, 0x0800
        out     dx, ax
        ret

; cfg_read - EAX = a config address; returns the dword in EAX. Clobbers RDX.
cfg_read:
        mov     dx, 0xCF8
        out     dx, eax
        mov     dx, 0xCFC
        in      eax, dx
        ret
%endif
%ifdef FAULT
        cli
        lidt    [null_idt]
        int3                            ; no IDT: #GP, #DF, then the triple fault
.forever:
        hlt
        jmp     .forever
%endif
%ifdef RANGE
        mov     rax, 0x8000000000000001 ; EFI_LOAD_ERROR
        add     rsp, 0x28
        ret
%endif
%ifdef RETURN
        xor     eax, eax                ; EFI_SUCCESS: back to the chooser's StartImage
        add     rsp, 0x28
        ret
%endif

; serial_init - COM1 as the seed sets it. Clobbers RAX, RDX.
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
        mov     al, 0x03
        out     dx, al
        mov     dx, COM1 + 2
        mov     al, 0xC7
        out     dx, al
        mov     dx, COM1 + 4
        mov     al, 0x03
        out     dx, al
        ret

; serial_puts - RSI = a NUL-terminated string, polled out. Clobbers RAX, RDX, RSI.
serial_puts:
.next:
        mov     al, [rsi]
        test    al, al
        jz      .done
        mov     ah, al
        mov     dx, COM1 + 5
.wait:
        in      al, dx
        test    al, 0x20
        jz      .wait
        mov     al, ah
        mov     dx, COM1
        out     dx, al
        inc     rsi
        jmp     .next
.done:
        ret

        align   FILE_ALIGN, db 0
text_size       equ     $ - text_start

; ===========================================================================
data_start:

%ifdef HANG1
msg_kind:       db      'badseed: hang1', 13, 10, 0
%endif
%ifdef HANG6
msg_kind:       db      'badseed: hang6', 13, 10, 0
msg_armed:      db      'badseed: armed', 13, 10, 0
msg_no_tco:     db      'badseed: no tco', 13, 10, 0
%endif
%ifdef FAULT
msg_kind:       db      'badseed: fault', 13, 10, 0
                align   8, db 0
null_idt:       dw      0
                dq      0
%endif
%ifdef RANGE
msg_kind:       db      'badseed: range ran', 13, 10, 0
%endif
%ifdef RETURN
msg_kind:       db      'badseed: return', 13, 10, 0
%endif

        align   16, db 0
data_raw_size   equ     $ - data_start

        align   FILE_ALIGN, db 0
data_virt_size  equ     $ - data_start
image_size      equ     $ - $$
