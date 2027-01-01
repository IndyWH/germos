; ============================================================================
; stage9/fixtures/standin9b.asm - ring 9b item 2: the hands gate's handoff
; stand-in (stage9/plan-9b.md, item 2: "a handoff stand-in").
;
; Until the chooser exists (item 6), the hands gate starts the seed through
; this small PE32+ EFI application, put at \EFI\BOOT\BOOTX64.EFI of the boot
; partition. It does only what HANDS.md 8.2 says every start does, and none
; of the chooser's rules:
;
;   1. COM1 set up as the seed sets it up, and one line: "standin: alive".
;   2. With its flag 1: one page from AllocatePages (AllocateMaxAddress below
;      4 GiB, EfiRuntimeServicesData), the 64-byte block copied into it, and
;      InstallConfigurationTable with the handoff's GUID (HANDS.md 8.7).
;      "standin: handoff installed". With its flag 0: nothing installed,
;      "standin: no handoff".
;   3. LoadImage(FALSE, its own handle, its partition's DevicePath followed by
;      the file path node \EFI\GermOS\SEED.EFI and the end node, no buffer):
;      the firmware reads the file. "standin: start SEED.EFI", then
;      StartImage. Any failure: "standin: failed" and the status returned.
;
; The checker (stage9/checkhands.py) writes the flag and the block into a
; copy, at the marker GERMSTND: the 8-byte marker, the flag (u32), 4 zero
; bytes, then the 64 bytes. The committed binary holds flag 0 and zeros.
;
; It carries no relocations and no absolute address (default rel), and is
; not marked relocations-stripped, so the firmware may put it anywhere:
; its ImageBase lies above the twin's memory, far from the seed's fixed range
; (0x400000 to 0x686000 for seed 4).
;
; Built with:  nasm -f bin stage9/fixtures/standin9b.asm -o stage9/fixtures/standin9b.bin
; ============================================================================

bits 64
default rel
org 0                           ; file offsets == RVAs

%define IMAGE_BASE      0x0000000020000000
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000

%define COM1            0x3F8

%define BS_ALLOCATE_PAGES       0x28
%define BS_HANDLE_PROTOCOL      0x98
%define BS_INSTALL_CONFIG_TABLE 0xC0
%define BS_LOAD_IMAGE           0xC8
%define BS_START_IMAGE          0xD0

%define PATH_MAX        1024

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
        dw      0x0022                  ; EXECUTABLE_IMAGE | LARGE_ADDRESS_AWARE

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
        dd      image_size
        dd      headers_size
        dd      0
        dw      10                      ; Subsystem: EFI application
        dw      0
        dq      0x10000, 0x10000, 0x10000, 0x10000
        dd      0
        dd      16
        times   16 dq 0                 ; no data directory: no relocations needed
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

; efi_main(ImageHandle RCX, SystemTable RDX). Five pushes from an entry RSP of
; 8 mod 16 leave it 16-aligned; 0x40 below it is every call's shadow space and
; room for LoadImage's fifth and sixth arguments.
efi_main:
        push    rbx
        push    rsi
        push    rdi
        push    r12
        push    r13
        sub     rsp, 0x40
        cld
        mov     [image_handle], rcx
        mov     rbx, [rdx + 0x60]       ; SystemTable->BootServices
        call    serial_init
        lea     rsi, [msg_alive]
        call    serial_puts

        cmp     dword [flag], 0
        jne     .install
        lea     rsi, [msg_none]
        call    serial_puts
        jmp     .load
.install:
        mov     eax, 0xFFFFFFFF         ; zero-extended: below 4 GiB
        mov     [page], rax
        mov     ecx, 1                  ; AllocateMaxAddress
        mov     edx, 6                  ; EfiRuntimeServicesData
        mov     r8d, 1
        lea     r9, [page]
        call    [rbx + BS_ALLOCATE_PAGES]
        test    rax, rax
        jnz     .fail
        mov     rdi, [page]
        lea     rsi, [block]
        mov     ecx, 64
        rep     movsb
        lea     rcx, [hand_guid]
        mov     rdx, [page]
        call    [rbx + BS_INSTALL_CONFIG_TABLE]
        test    rax, rax
        jnz     .fail
        lea     rsi, [msg_installed]
        call    serial_puts

.load:
        mov     rcx, [image_handle]     ; our LoadedImage: its DeviceHandle
        lea     rdx, [li_guid]
        lea     r8, [li_ptr]
        call    [rbx + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .fail
        mov     rax, [li_ptr]
        mov     rcx, [rax + 0x18]       ; EFI_LOADED_IMAGE.DeviceHandle
        lea     rdx, [dp_guid]
        lea     r8, [dev_dp]
        call    [rbx + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .fail
        mov     rsi, [dev_dp]           ; the partition's path, up to its end node
        lea     rdi, [path_buf]
        lea     r12, [path_buf + PATH_MAX - file_node_len - 4]
.node:
        cmp     byte [rsi], 0x7F
        je      .end_node
        movzx   ecx, word [rsi + 2]
        cmp     ecx, 4
        jb      .bad_path
        lea     rax, [rdi + rcx]
        cmp     rax, r12
        ja      .bad_path
        rep     movsb
        jmp     .node
.end_node:
        lea     rsi, [file_node]
        mov     ecx, file_node_len
        rep     movsb
        mov     dword [rdi], 0x0004FF7F ; the end node: 7F FF 04 00
        xor     ecx, ecx                ; BootPolicy FALSE
        mov     rdx, [image_handle]
        lea     r8, [path_buf]
        xor     r9d, r9d                ; no buffer: the firmware reads the file
        mov     qword [rsp + 0x20], 0
        lea     rax, [child]
        mov     [rsp + 0x28], rax
        call    [rbx + BS_LOAD_IMAGE]
        test    rax, rax
        jnz     .fail
        lea     rsi, [msg_start]
        call    serial_puts
        mov     rcx, [child]
        xor     edx, edx
        xor     r8d, r8d
        call    [rbx + BS_START_IMAGE]
        jmp     .fail
.bad_path:
        mov     rax, 0x8000000000000002 ; EFI_INVALID_PARAMETER
.fail:
        mov     r13, rax
        lea     rsi, [msg_failed]
        call    serial_puts
        mov     rax, r13
        test    rax, rax
        jnz     .out
        mov     rax, 0x8000000000000001 ; EFI_LOAD_ERROR
.out:
        add     rsp, 0x40
        pop     r13
        pop     r12
        pop     rdi
        pop     rsi
        pop     rbx
        ret

; serial_init - COM1 as the seed sets it: divisor 1, 8N1, FIFO 0xC7, MCR 0x03,
; no interrupts. Clobbers RAX, RDX.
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

marker:         db      'GERMSTND'
flag:           dd      0               ; 1: install the block; 0: no handoff
                dd      0
block:          times   64 db 0         ; HANDS.md 8.7's 64 bytes, written by the checker

hand_guid:      dd      0xA0E320C5      ; a0e320c5-7fa1-4be7-924e-eb16e80d738d
                dw      0x7FA1, 0x4BE7
                db      0x92, 0x4E, 0xEB, 0x16, 0xE8, 0x0D, 0x73, 0x8D
li_guid:        dd      0x5B1B31A1      ; EFI_LOADED_IMAGE_PROTOCOL
                dw      0x9562, 0x11D2
                db      0x8E, 0x3F, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B
dp_guid:        dd      0x09576E91      ; EFI_DEVICE_PATH_PROTOCOL
                dw      0x6D3F, 0x11D2
                db      0x8E, 0x39, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B

file_node:      db      0x04, 0x04      ; media, file path
                dw      file_node_len
                dw      __utf16__('\EFI\GermOS\SEED.EFI'), 0
file_node_len   equ     $ - file_node

msg_alive:      db      'standin: alive', 13, 10, 0
msg_none:       db      'standin: no handoff', 13, 10, 0
msg_installed:  db      'standin: handoff installed', 13, 10, 0
msg_start:      db      'standin: start SEED.EFI', 13, 10, 0
msg_failed:     db      'standin: failed', 13, 10, 0

        align   16, db 0
data_raw_size   equ     $ - data_start

bss_start:
image_handle:   dq      0
page:           dq      0
li_ptr:         dq      0
dev_dp:         dq      0
child:          dq      0
path_buf:       times   PATH_MAX db 0

        align   FILE_ALIGN, db 0
data_virt_size  equ     $ - data_start
image_size      equ     $ - $$
