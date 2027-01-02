; ============================================================================
; stage9/chooser.asm - ring 9b item 6: the chooser (stage9/HANDS.md section 8).
;
; A PE32+ EFI application at \EFI\BOOT\BOOTX64.EFI and
; \EFI\Microsoft\Boot\bootmgfw.efi of GermOS's boot partition. At every start
; of a machine with no stick it reads the record (HANDS.md 7.2), starts one
; seed - the fixed file \EFI\GermOS\SEED.EFI, or the seed in place a, b or c -
; and says one line on COM1 for each start (8.3):
;
;       chooser: start WHAT try TRY seq SEQ why WHY
;
; In doubt it starts the file. It writes nothing but the record's copies
; (partition sectors 1,024 and 1,032) and, for a failed try, that try's
; place header; disk_write is the only routine that calls WriteBlocks and it
; checks its bound before every call. A try is started only after its
; `trying` note was written, flushed and read back (rule 6), and only with the
; TCO watchdog armed (8.5).
;
; Built, release and test builds (stage9/test-seeds.md), from the repo root:
;   nasm -f bin -i stage9/ stage9/chooser.asm -o stage9/out/chooser.efi
;   -D SHOW_FLUSH    also says "chooser: flush S" after rule 6's FlushBlocks
;   -D PLANT_NOTE    rule 6's write aimed one sector past the partition's end
;   -D PLANT_FAULTS  a fault table the twin's checker fills in, around every
;                    ReadBlocks, WriteBlocks and FlushBlocks of this program
; Each test build only adds lines to the release's source (ruling 90).
;
; The steps of 8.2 are one routine each, named by their rule: rule1_partition,
; rule2_records, decide (rule 3), rule4_trying, rule5_try_whole, rule6_note,
; rule7_arm_load, rule8_start, and 8.2's outcomes go_good, go_fail, go_file
; (own is go_file with why own). The loads are 8.6 (load_image), the handoff
; 8.7 (hand_install), the line 8.3 (say_line), the watchdog 8.5 (tco_*).
;
; Position independent (default rel, no absolute address anywhere); it
; carries a base relocation directory whose one block holds only padding
; entries, so the firmware may put it anywhere (8.1). It never calls
; ExitBootServices.
; ============================================================================

bits 64
default rel
org 0                                   ; file offsets == RVAs

; ------------------------------------------------------------- constants ---
%define IMAGE_BASE      0x0000000020000000      ; a preference only: it relocates
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000

%define COM1            0x3F8
%define THRE_POLLS      100000          ; a transmitter that never empties holds no one

%define SECTOR          512
%define CAPACITY        1048064         ; a seed: 1 to 2,047 sectors' worth (7.2, 7.3)
%define BUF_PAGES       256             ; 1 MiB: the file's 1,048,065 bytes fit
%define RESERVED        8192            ; 7.1: the reserved sectors
%define REC0            1024            ; 7.1: the record's copies
%define REC1            1032
%define PATH_MAX        1024            ; the device path copy
%define NODE_ROOM       64              ; a file node (at most 52) and the end node
%define MOVES_MAX       8               ; 8.6: buffers tried before a load is refused

%define EFI_LOAD_ERROR          0x8000000000000001
%define EFI_INVALID_PARAMETER   0x8000000000000002
%define EFI_UNSUPPORTED         0x8000000000000003
%define EFI_DEVICE_ERROR        0x8000000000000007
%define EFI_WRITE_PROTECTED     0x8000000000000008

%define ST_BOOT_SERVICES        0x60
%define BS_ALLOCATE_PAGES       0x28
%define BS_FREE_PAGES           0x30
%define BS_HANDLE_PROTOCOL      0x98
%define BS_INSTALL_CONFIG       0xC0
%define BS_LOAD_IMAGE           0xC8
%define BS_START_IMAGE          0xD0
%define BS_UNLOAD_IMAGE         0xE0
%define ALLOCATE_MAX_ADDRESS    1
%define EFI_LOADER_DATA         2
%define EFI_RUNTIME_DATA        6

%define LI_DEVICE_HANDLE        0x18
%define LI_IMAGE_BASE           0x40
%define LI_IMAGE_SIZE           0x48
%define BIO_MEDIA               0x08
%define BIO_READ                0x18
%define BIO_WRITE               0x20
%define BIO_FLUSH               0x28
%define MEDIA_ID                0x00
%define MEDIA_BLOCK_SIZE        0x0C
%define MEDIA_IO_ALIGN          0x10
%define MEDIA_LAST_BLOCK        0x18
%define SFS_OPEN_VOLUME         0x08
%define FILE_OPEN               0x08
%define FILE_CLOSE              0x10
%define FILE_READ               0x20

%define REC_SEQ         12              ; 7.2's fields
%define REC_GOOD        16
%define REC_STATE       20
%define REC_TP          24
%define REC_TL          28
%define REC_SHA         32
%define REC_CRC         508
%define ST_TRY          1
%define ST_TRYING       2
%define ST_FAILED       3

%define WHAT_NONE       4               ; 8.3: 0 file, 1 a, 2 b, 3 c, 4 none
%define WHY_GOOD        1               ; 8.7's numbers
%define WHY_RECORD      2
%define WHY_CHECK       3
%define WHY_TRY         4
%define WHY_TRYFAIL     5
%define WHY_NOTE        6
%define WHY_LOAD        7
%define WHY_TRYING      8
%define WHY_OWN         9

%define LPC_CFG         0x8000F800      ; PCI 00:1f.0, config enable set
%define TCO_RLD         0x00
%define TCO1_STS        0x04
%define TCO2_STS        0x06
%define TCO1_CNT        0x08
%define TCO_TMR         0x12
%define SMI_EN          0x30            ; PMBASE + 0x30: TCO_EN is bit 13
%define GCS             0x3410          ; RCBA + 0x3410: NO_REBOOT is bit 5
%define TCO_ARM_VALUE   100             ; 8.5: about 60 s on the HP, 120 s in the twin

%define PLANT_MAX       8               ; PLANT_FAULTS' table: 8 pairs at most

; A frame for a routine that calls the firmware: RSP aligned to 16 whatever
; the caller's, 32 bytes of shadow space, arguments 5 and 6 at +0x20 and
; +0x28, locals at +0x30 to +0x58. UNFRAME leaves the flags alone.
%macro FRAME 0
        push    rbp
        mov     rbp, rsp
        and     rsp, -16
        sub     rsp, 0x60
%endmacro
%macro UNFRAME 0
        mov     rsp, rbp
        pop     rbp
        ret
%endmacro
%macro NAME5 1
%%s:    db      %1
        times   5 - ($ - %%s) db 0
%endmacro
%macro NAME8 1
%%s:    db      %1
        times   8 - ($ - %%s) db 0
%endmacro

; ------------------------------------------------------------- PE header ---
dos_header:
        db      'MZ'
        times   0x3C - ($ - $$) db 0
        dd      pe_header

pe_header:
        db      'PE', 0, 0
        dw      0x8664                  ; Machine: x86-64
        dw      3                       ; NumberOfSections
        dd      0, 0, 0
        dw      opt_header_end - opt_header
        dw      0x0022                  ; EXECUTABLE_IMAGE | LARGE_ADDRESS_AWARE; not stripped

opt_header:
        dw      0x020B                  ; PE32+
        db      0, 0
        dd      text_size               ; SizeOfCode
        dd      reloc_raw_size + data_raw_size
        dd      bss_size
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
        dd      16                      ; NumberOfRvaAndSizes
        dq      0, 0, 0, 0, 0           ; export, import, resource, exception, security
        dd      reloc_start, reloc_size ; 5: base relocations
        times   10 dq 0
opt_header_end:

section_table:
        db      '.text', 0, 0, 0
        dd      text_size, text_start, text_size, text_start
        dd      0, 0
        dw      0, 0
        dd      0x60000020              ; CODE | EXECUTE | READ
        db      '.reloc', 0, 0
        dd      reloc_size, reloc_start, reloc_raw_size, reloc_start
        dd      0, 0
        dw      0, 0
        dd      0x42000040              ; INITIALIZED_DATA | DISCARDABLE | READ
        db      '.data', 0, 0, 0
        dd      data_virt_size, data_start, data_raw_size, data_start
        dd      0, 0
        dw      0, 0
        dd      0xC0000040              ; INITIALIZED_DATA | READ | WRITE

        align   FILE_ALIGN, db 0
headers_size    equ     $ - $$

; ===========================================================================
text_start:

; efi_main - RCX = the chooser's image handle, RDX = the system table.
; Returns only when nothing could be started (EFI_LOAD_ERROR, 8.2 "the file"):
; every start that succeeds never comes back.
efi_main:
        push    rbx
        push    rbp
        push    rsi
        push    rdi
        push    r12
        push    r13
        push    r14
        push    r15
        mov     rbp, rsp
        and     rsp, -16
        sub     rsp, 0x40
        cld
        mov     [image_handle], rcx
        mov     rax, [rdx + ST_BOOT_SERVICES]
        mov     [bs], rax
        call    rule1_partition         ; CF: own
        mov     ecx, WHY_OWN
        jc      .file
        call    rule2_records           ; CF: no valid copy
        mov     ecx, WHY_RECORD
        jc      .file
        call    decide                  ; rules 3 to 8; back only through start none
        jmp     .out
.file:
        call    go_file
.out:
        mov     rsp, rbp
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rdi
        pop     rsi
        pop     rbp
        pop     rbx
        ret

; ------------------------------------------------------- 8.2's rules -------

; rule1_partition - 8.2 rule 1: COM1 set up; the partition found through the
; LoadedImage's DeviceHandle (its DevicePath copied, its last hard-drive node
; giving the first LBA and the length; its BlockIo of 512-byte blocks whose
; length agrees); partition sector 0 read and checked (7.1). CF on any
; failure, a failed read included: the caller starts the file, why own, and
; its handoff names no partition (have_part 0, ruling 105).
rule1_partition:
        FRAME
        call    serial_init
        mov     rcx, [image_handle]
        lea     rdx, [guid_loaded_image]
        lea     r8, [li]
        mov     rax, [bs]
        call    [rax + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .no
        mov     rax, [li]
        test    rax, rax
        jz      .no
        mov     rcx, [rax + LI_DEVICE_HANDLE]
        test    rcx, rcx
        jz      .no
        mov     [dev_handle], rcx
        lea     rdx, [guid_device_path]
        lea     r8, [dev_dp]
        mov     rax, [bs]
        call    [rax + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .no
        call    dp_walk                 ; CF: no usable hard-drive node
        jc      .no
        mov     rcx, [dev_handle]
        lea     rdx, [guid_block_io]
        lea     r8, [bio_found]
        mov     rax, [bs]
        call    [rax + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .no
        call    bio_check               ; sets bio only if it is fit to use
        jc      .no
        xor     eax, eax
        mov     ecx, 1
        lea     rsi, [sec0]
        call    disk_read
        test    rax, rax
        jnz     .no
        call    sector0_check
        jnc     .out
.no:
        mov     dword [have_part], 0    ; ruling 105: the handoff names no partition
        stc
.out:
        UNFRAME

; rule2_records - 8.2 rule 2: both copies read, each read that fails made once
; more at once; a copy unreadable twice is zeroed and read back before
; anything is started; a zeroing that fails holds the chooser (nothing more is
; written: disk_write refuses while held). CF when no copy is valid (the file,
; why record); else RSI = the newest (7.2).
rule2_records:
        FRAME
        mov     dword [read_done], 1
        xor     edx, edx
        mov     ecx, 2
        call    copy_read
        setc    byte [rsp + 0x30]       ; copy 0 unreadable twice
        mov     edx, 1
        mov     ecx, 2
        call    copy_read
        setc    byte [rsp + 0x31]       ; copy 1 unreadable twice
        cmp     byte [rsp + 0x30], 0
        je      .copy1
        xor     eax, eax
        call    zero_copy               ; CF: held, no second zeroing
        jc      .decided
.copy1:
        cmp     byte [rsp + 0x31], 0
        je      .decided
        mov     eax, 1
        call    zero_copy
.decided:
        call    rec_newest              ; CF: no valid copy
        UNFRAME

; decide - rules 3 to 8 by the newest copy's state. Rule 3: settled or
; failed, good, why good. try_place is set only for try and trying: it is the
; one place header disk_write may write.
decide:
        call    rec_newest
        mov     eax, [rsi + REC_STATE]
        cmp     eax, ST_TRY
        jb      .rule3
        cmp     eax, ST_FAILED
        je      .rule3
        mov     ecx, [rsi + REC_TP]
        mov     [try_place], ecx
        cmp     eax, ST_TRYING
        je      rule4_trying
        call    rule5_try_whole         ; CF: not whole, or not the record's seed
        jnc     .note
        call    go_fail
        mov     ecx, WHY_TRYFAIL
        jmp     go_good
.note:
        call    rule6_note              ; CF: no note, no try
        jnc     .arm
        mov     ecx, WHY_NOTE
        jmp     go_good
.arm:
        call    rule7_arm_load          ; CF: refused, the watchdog halted, failed
        jnc     .start
        mov     ecx, WHY_LOAD
        jmp     go_good
.start:
        call    rule8_start             ; back only if StartImage returned
        mov     ecx, WHY_LOAD
        jmp     go_good
.rule3:
        mov     ecx, WHY_GOOD
        jmp     go_good

; rule4_trying - 8.2 rule 4: the try started last time was never kept. The
; watchdog's evidence cleared and the timer halted (8.5), so the good seed's
; parts are not blamed; fail; good, why trying.
rule4_trying:
        call    tco_find
        call    tco_clear
        call    go_fail
        mov     ecx, WHY_TRYING
        jmp     go_good

; rule5_try_whole - 8.2 rule 5: CF unless the try place is whole (7.3) and
; holds the seed the record names (its length and SHA-256). Whole, the seed
; is in the buffer, the bytes rule 7 loads.
rule5_try_whole:
        mov     eax, [try_place]
        call    place_whole
        jc      .out
        call    rec_newest
        mov     eax, [rsi + REC_TL]
        cmp     rax, [img_len]
        jne     .no
        add     rsi, REC_SHA
        lea     rdi, [img_sha]
        mov     ecx, 32
        repe    cmpsb
        jne     .no
        clc
        ret
.no:
        stc
.out:
        ret

; rule6_note - 8.2 rule 6: held, no note (CF). Else the record, state trying,
; to the copy that is not the newest (in memory too once WriteBlocks says it
; is written); FlushBlocks (EFI_UNSUPPORTED counts as done); both copies read
; back, which replaces what memory holds. CF, and no more writes by the caller, if a
; write, the flush or a read failed, or the newest is not byte for byte the
; record written (so at seq 0xFFFFFFFF, whose next is 0 and not valid).
rule6_note:
        FRAME
        cmp     dword [held], 0
        jne     .no
        mov     ecx, ST_TRYING
        call    rec_build               ; the record in recnew; EAX = its copy's sector
        mov     [rsp + 0x38], rdx
%ifdef PLANT_NOTE
        mov     rax, [part_len]         ; test build: one sector past the partition's end
%endif
        lea     rsi, [recnew]
        call    disk_write
        test    rax, rax
        jnz     .no
        mov     rdx, [rsp + 0x38]
        call    rec_commit              ; written, as far as WriteBlocks says: SEQ counts it
        call    disk_flush
%ifdef SHOW_FLUSH
        mov     [rsp + 0x30], rax
        call    say_flush               ; test build: chooser: flush S
        mov     rax, [rsp + 0x30]
%endif
        test    rax, rax
        jz      .flushed
        mov     rcx, EFI_UNSUPPORTED
        cmp     rax, rcx
        jne     .no
.flushed:
        xor     edx, edx
        mov     ecx, 1
        call    copy_read
        jc      .no
        mov     edx, 1
        mov     ecx, 1
        call    copy_read
        jc      .no
        call    rec_newest
        jc      .no
        lea     rdi, [recnew]
        mov     ecx, 512
        repe    cmpsb
        jne     .no
        clc
        jmp     .out
.no:
        stc
.out:
        UNFRAME

; rule7_arm_load - 8.2 rule 7: the watchdog armed (8.5) before the try's seed
; is loaded (8.6, from the bytes rule 5 checked). Refused: the watchdog
; halted, fail, CF.
rule7_arm_load:
        call    tco_find
        call    tco_arm
        mov     eax, [try_place]
        call    load_image
        jnc     .out
        call    tco_halt
        call    go_fail
        stc
.out:
        ret

; rule8_start - 8.2 rule 8: the try place started, try yes, why try. Back
; only if StartImage returned (the image unloaded): a refused load, as rule 7's.
rule8_start:
        mov     eax, [try_place]
        mov     edx, 1
        mov     ecx, WHY_TRY
        call    start_image
        call    tco_halt
        call    go_fail
        ret

; go_good - 8.2 "good": ECX = the why. The good place is the file: the file,
; with the why given. Else the good place whole: started, try no, the why
; given; not whole: the file, why check; its load refused, or StartImage
; returned: the file, why load.
go_good:
        FRAME
        mov     [rsp + 0x30], rcx
        call    rec_newest
        mov     eax, 0                  ; no newest (never after rule 2): the file
        jc      .place
        mov     eax, [rsi + REC_GOOD]
.place:
        mov     [rsp + 0x38], rax
        test    eax, eax
        jz      .given
        call    place_whole
        mov     ecx, WHY_CHECK
        jc      .file
        mov     eax, [rsp + 0x38]
        call    load_image
        mov     ecx, WHY_LOAD
        jc      .file
        mov     eax, [rsp + 0x38]
        xor     edx, edx
        mov     rcx, [rsp + 0x30]
        call    start_image             ; back only if StartImage returned
        mov     ecx, WHY_LOAD
        jmp     .file
.given:
        mov     rcx, [rsp + 0x30]
.file:
        call    go_file
        UNFRAME

; go_fail - 8.2 "fail": held, nothing. Else the record, state failed, all else
; as the newest has it, to the copy that is not the newest; then 512 zero
; bytes over the try place's header. Errors here change nothing.
go_fail:
        FRAME
        cmp     dword [held], 0
        jne     .out
        mov     ecx, ST_FAILED
        call    rec_build
        mov     [rsp + 0x30], rdx
        lea     rsi, [recnew]
        call    disk_write
        test    rax, rax
        jnz     .header
        mov     rdx, [rsp + 0x30]
        call    rec_commit
.header:
        mov     eax, [try_place]
        shl     eax, 11                 ; place p's header: partition sector 2,048 p
        lea     rsi, [zero_sector]
        call    disk_write
.out:
        UNFRAME

; go_file - 8.2 "the file" (and "own"): ECX = the why. \EFI\GermOS\SEED.EFI
; read (1 to 1,048,064 bytes), loaded (8.6) and started. If that fails, or its
; StartImage returns, no handoff is left behind, the line says start none, why
; own, and EFI_LOAD_ERROR goes back to the firmware.
go_file:
        FRAME
        mov     [rsp + 0x30], rcx
        call    file_read
        jc      .none
        xor     eax, eax
        call    load_image
        jc      .none
        xor     eax, eax
        xor     edx, edx
        mov     rcx, [rsp + 0x30]
        call    start_image
.none:
        call    hand_remove
        mov     eax, WHAT_NONE
        xor     edx, edx
        mov     ecx, WHY_OWN
        call    say_line
        mov     rax, EFI_LOAD_ERROR
        UNFRAME

; ------------------------------------------------------- 8.6 and 8.7 -------

; place_whole - EAX = a place, 1 to 3: CF unless it is whole (7.3): its header
; read and valid for this place, every sector its length fills read into the
; buffer in one ReadBlocks, and their first length bytes' SHA-256 the
; header's. Whole: img_len and img_sha are the seed's.
place_whole:
        FRAME
        mov     [rsp + 0x30], rax
        shl     eax, 11
        mov     [rsp + 0x38], rax       ; the header's sector
        mov     ecx, 1
        lea     rsi, [hdr]
        call    disk_read
        test    rax, rax
        jnz     .no
        lea     rsi, [hdr]
        mov     ecx, [rsp + 0x30]
        call    hdr_valid               ; the length is 1 to 1,048,064 only if valid
        jc      .no
        call    buf_get
        jc      .no
        mov     eax, [hdr + 16]
        mov     [img_len], rax
        add     eax, SECTOR - 1
        shr     eax, 9
        mov     ecx, eax                ; 1 to 2,047 sectors: inside the place, and the buffer
        mov     rax, [rsp + 0x38]
        inc     eax
        mov     rsi, [buf_ptr]
        call    disk_read
        test    rax, rax
        jnz     .no
        call    img_hash
        lea     rsi, [hdr + 32]
        lea     rdi, [img_sha]
        mov     ecx, 32
        repe    cmpsb
        jne     .no
        clc
        jmp     .out
.no:
        mov     qword [img_len], 0
        stc
.out:
        UNFRAME

; file_read - \EFI\GermOS\SEED.EFI through the partition's SimpleFileSystem
; into the buffer. Read is asked again until it gives 0 bytes (a short read
; is not the end); more than asked, an error, 0 bytes in all or more than
; 1,048,064: CF. Read, img_len and img_sha are the file's.
file_read:
        FRAME
        mov     qword [img_len], 0
        mov     rcx, [dev_handle]
        test    rcx, rcx
        jz      .no
        lea     rdx, [guid_sfs]
        lea     r8, [sfs]
        mov     rax, [bs]
        call    [rax + BS_HANDLE_PROTOCOL]
        test    rax, rax
        jnz     .no
        mov     rcx, [sfs]
        test    rcx, rcx
        jz      .no
        lea     rdx, [root]
        call    [rcx + SFS_OPEN_VOLUME]
        test    rax, rax
        jnz     .no
        mov     rcx, [root]
        lea     rdx, [file]
        lea     r8, [seed_node + 4]
        mov     r9d, 1                  ; EFI_FILE_MODE_READ
        mov     qword [rsp + 0x20], 0
        call    [rcx + FILE_OPEN]
        test    rax, rax
        jnz     .close_root
        call    buf_get
        jc      .close_file
        mov     qword [rsp + 0x30], 0   ; bytes read
.read:
        mov     eax, CAPACITY + 1
        sub     rax, [rsp + 0x30]       ; at least 1: the total is at most 1,048,064 here
        mov     [rsp + 0x38], rax       ; asked
        mov     [rsp + 0x40], rax       ; in: asked; out: given
        mov     rcx, [file]
        lea     rdx, [rsp + 0x40]
        mov     r8, [buf_ptr]
        add     r8, [rsp + 0x30]
        call    [rcx + FILE_READ]
        test    rax, rax
        jnz     .close_file
        mov     rax, [rsp + 0x40]
        test    rax, rax
        jz      .end
        cmp     rax, [rsp + 0x38]
        ja      .close_file             ; more than asked: not trusted
        add     [rsp + 0x30], rax
        cmp     qword [rsp + 0x30], CAPACITY
        ja      .close_file             ; 1,048,065 bytes: too big
        jmp     .read
.end:
        mov     rax, [rsp + 0x30]
        mov     [img_len], rax
.close_file:
        mov     rcx, [file]
        call    [rcx + FILE_CLOSE]
.close_root:
        mov     rcx, [root]
        call    [rcx + FILE_CLOSE]
        cmp     qword [img_len], 0
        je      .no
        call    img_hash
        clc
        jmp     .out
.no:
        stc
.out:
        UNFRAME

; load_image - 8.6: EAX = what is loaded (0 the file, 1 to 3 a place), from
; the buffer's img_len bytes. An image with relocations stripped has a range,
; ImageBase to ImageBase + SizeOfImage: the chooser itself in it is a refused
; load; the handoff's page in it is given back; the buffer in it is replaced
; by one outside. Then LoadImage(FALSE, the chooser, the partition's path and
; a file node, the buffer); a refusal's handle is unloaded. CF: refused.
load_image:
        FRAME
        mov     [rsp + 0x30], rax
        call    pe_range
        cmp     dword [range_set], 0
        je      .load
        mov     rax, [li]
        test    rax, rax
        jz      .no
        mov     rdi, [rax + LI_IMAGE_BASE]
        mov     rcx, [rax + LI_IMAGE_SIZE]
        call    in_range
        jc      .no                     ; the range holds the chooser itself
        mov     rdi, [hand_page]
        test    rdi, rdi
        jz      .buffer
        mov     ecx, 4096
        call    in_range
        jnc     .buffer
        call    hand_remove
.buffer:
        mov     rdi, [buf_ptr]
        mov     ecx, BUF_PAGES * 4096
        call    in_range
        jnc     .load
        call    buf_move
        jc      .no
.load:
        mov     eax, [rsp + 0x30]
        call    path_for                ; R8 = the device path
        mov     qword [child], 0
        xor     ecx, ecx                ; BootPolicy FALSE
        mov     rdx, [image_handle]
        mov     r9, [buf_ptr]
        mov     rax, [img_len]
        mov     [rsp + 0x20], rax
        lea     rax, [child]
        mov     [rsp + 0x28], rax
        mov     rax, [bs]
        call    [rax + BS_LOAD_IMAGE]
        test    rax, rax
        jz      .out                    ; CF clear: loaded
        call    child_unload
.no:
        stc
.out:
        UNFRAME

; start_image - EAX = what (0 to 3), EDX = try (0 or 1), ECX = the why, the
; image loaded (child): the handoff installed (8.7), the line said (8.3), then
; StartImage. Back only if StartImage returned, or a place's handoff could not
; be installed (then nothing was said); either way the image is unloaded. The
; file whose handoff cannot be installed starts all the same, with none (any
; earlier one taken out): it is the last thing there is to start, and a seed
; with no handoff says place none and refuses every seed order (8.7).
start_image:
        FRAME
        mov     [rsp + 0x30], rax
        mov     [rsp + 0x38], rdx
        mov     [rsp + 0x40], rcx
        call    hand_install
        jnc     .say
        cmp     qword [rsp + 0x30], 0
        jne     .unload
        call    hand_remove
.say:
        mov     rax, [rsp + 0x30]
        mov     rdx, [rsp + 0x38]
        mov     rcx, [rsp + 0x40]
        call    say_line
        mov     rcx, [child]
        xor     edx, edx
        xor     r8d, r8d
        mov     rax, [bs]
        call    [rax + BS_START_IMAGE]
.unload:
        call    child_unload
        UNFRAME

; hand_install - 8.7: EAX = started, EDX = try, ECX = why. One page from
; AllocatePages (below 4 GiB, EfiRuntimeServicesData, kept for the next start
; unless it lies in the seed's range), zeroed, its 64 bytes written, then
; InstallConfigurationTable. A held chooser names no partition. CF: failed.
hand_install:
        FRAME
        mov     [rsp + 0x30], rax
        mov     [rsp + 0x38], rdx
        mov     [rsp + 0x40], rcx
        call    seq_now
        jnc     .seq
        xor     eax, eax                ; the line's seq, or 0
.seq:
        mov     [rsp + 0x48], rax
        cmp     qword [hand_page], 0
        jne     .have
        mov     ecx, 1
        mov     edx, EFI_RUNTIME_DATA
        call    pages_alloc
        jc      .out
        mov     [hand_page], rax
.have:
        mov     rdi, [hand_page]
        mov     ecx, 4096
        call    in_range
        jnc     .fill
        call    hand_remove             ; never inside the range of the seed it starts
        stc
        jmp     .out
.fill:
        mov     rdi, [hand_page]
        mov     ecx, 512
        xor     eax, eax
        rep     stosq
        mov     rdi, [hand_page]
        mov     rax, 'GERMHAND'
        mov     [rdi], rax
        mov     dword [rdi + 8], 1
        mov     dword [rdi + 12], 64
        cmp     dword [held], 0
        jne     .named
        cmp     dword [have_part], 0
        je      .named
        mov     rax, [part_first]
        mov     [rdi + 16], rax
        mov     rax, [part_len]
        mov     [rdi + 24], rax
.named:
        mov     eax, [rsp + 0x30]
        mov     [rdi + 32], eax
        mov     eax, [rsp + 0x38]
        mov     [rdi + 36], eax
        mov     eax, [rsp + 0x48]
        mov     [rdi + 40], eax
        mov     eax, [rsp + 0x40]
        mov     [rdi + 44], eax
        mov     rax, [img_sha]
        mov     [rdi + 48], rax
        mov     rsi, rdi
        mov     ecx, 60
        call    crc32
        mov     rdi, [hand_page]
        mov     [rdi + 60], eax
        lea     rcx, [guid_handoff]
        mov     rdx, rdi
        mov     rax, [bs]
        call    [rax + BS_INSTALL_CONFIG]
        test    rax, rax
        jz      .out                    ; CF clear
        stc
.out:
        UNFRAME

; hand_remove - the handoff's entry taken out of the configuration table, its
; page zeroed and given back. Nothing if there is none.
hand_remove:
        FRAME
        cmp     qword [hand_page], 0
        je      .out
        lea     rcx, [guid_handoff]
        xor     edx, edx
        mov     rax, [bs]
        call    [rax + BS_INSTALL_CONFIG]
        mov     rdi, [hand_page]
        mov     ecx, 512
        xor     eax, eax
        rep     stosq
        mov     rcx, [hand_page]
        mov     edx, 1
        mov     rax, [bs]
        call    [rax + BS_FREE_PAGES]
        mov     qword [hand_page], 0
.out:
        UNFRAME

; child_unload - UnloadImage on the last loaded image, if any.
child_unload:
        FRAME
        mov     rcx, [child]
        test    rcx, rcx
        jz      .out
        mov     rax, [bs]
        call    [rax + BS_UNLOAD_IMAGE]
        mov     qword [child], 0
.out:
        UNFRAME

; pe_range - 8.6: the buffer's image header read, every offset checked
; against img_len. Relocations stripped: range_set 1, range_lo ImageBase,
; range_hi ImageBase + SizeOfImage (at most 2^64 - 1). Else range_set 0.
pe_range:
        mov     dword [range_set], 0
        mov     rsi, [buf_ptr]
        mov     rcx, [img_len]
        cmp     rcx, 0x40
        jb      .out
        mov     eax, [rsi + 0x3C]       ; e_lfanew
        lea     rdx, [rax + 24 + 60]    ; through SizeOfImage
        cmp     rdx, rcx
        ja      .out
        cmp     dword [rsi + rax], 0x00004550   ; 'PE', 0, 0
        jne     .out
        cmp     word [rsi + rax + 24], 0x020B   ; PE32+
        jne     .out
        test    byte [rsi + rax + 22], 1        ; IMAGE_FILE_RELOCS_STRIPPED
        jz      .out
        mov     rdx, [rsi + rax + 24 + 24]      ; ImageBase
        mov     ecx, [rsi + rax + 24 + 56]      ; SizeOfImage
        mov     [range_lo], rdx
        add     rdx, rcx
        jnc     .hi
        mov     rdx, -1
.hi:
        mov     [range_hi], rdx
        mov     dword [range_set], 1
.out:
        ret

; in_range - RDI = an address, RCX = a length: CF when [RDI, RDI + RCX)
; meets the range pe_range found. Clobbers RAX.
in_range:
        cmp     dword [range_set], 0
        je      .no
        cmp     rdi, [range_hi]
        jae     .no
        lea     rax, [rdi + rcx]
        cmp     [range_lo], rax
        jae     .no
        stc
        ret
.no:
        clc
        ret

; buf_get - the seed's buffer: 256 pages below 4 GiB, EfiLoaderData, taken
; once. CF if there is none.
buf_get:
        cmp     qword [buf_ptr], 0
        jne     .have
        mov     ecx, BUF_PAGES
        mov     edx, EFI_LOADER_DATA
        call    pages_alloc
        jc      .out
        mov     [buf_ptr], rax
.have:
        clc
.out:
        ret

; buf_move - 8.6: the buffer lies in the seed's range. New buffers are taken,
; each one in the range kept until one outside is found (so none comes back
; twice), at most MOVES_MAX; the seed copied there, the old buffer and the
; kept ones given back. CF if none was found outside.
buf_move:
        FRAME
        mov     dword [rsp + 0x30], 0
.again:
        cmp     dword [rsp + 0x30], MOVES_MAX
        jae     .none
        inc     dword [rsp + 0x30]
        mov     ecx, BUF_PAGES
        mov     edx, EFI_LOADER_DATA
        call    pages_alloc
        jc      .none
        mov     [rsp + 0x38], rax
        mov     rdi, rax
        mov     ecx, BUF_PAGES * 4096
        call    in_range
        jnc     .found
        mov     eax, [moved_n]
        lea     rdx, [moved]
        mov     rcx, [rsp + 0x38]
        mov     [rdx + rax * 8], rcx
        inc     dword [moved_n]
        jmp     .again
.found:
        mov     rsi, [buf_ptr]
        mov     rdi, [rsp + 0x38]
        mov     rcx, [img_len]
        rep     movsb
        mov     rcx, [buf_ptr]
        mov     edx, BUF_PAGES
        mov     rax, [bs]
        call    [rax + BS_FREE_PAGES]
        mov     rax, [rsp + 0x38]
        mov     [buf_ptr], rax
        call    moved_free
        clc
        jmp     .out
.none:
        call    moved_free
        stc
.out:
        UNFRAME

; moved_free - every buffer buf_move kept given back.
moved_free:
        FRAME
.next:
        cmp     dword [moved_n], 0
        je      .out
        dec     dword [moved_n]
        mov     eax, [moved_n]
        lea     rdx, [moved]
        mov     rcx, [rdx + rax * 8]
        mov     edx, BUF_PAGES
        mov     rax, [bs]
        call    [rax + BS_FREE_PAGES]
        jmp     .next
.out:
        UNFRAME

; pages_alloc - ECX = pages, EDX = the memory type: AllocatePages below
; 4 GiB. RAX = the first page; CF if the firmware refused, or gave an address
; that is not page aligned or does not end below 4 GiB (then given back).
pages_alloc:
        FRAME
        mov     [rsp + 0x30], rcx
        mov     eax, 0xFFFFFFFF
        mov     [rsp + 0x38], rax       ; in: the highest address; out: the pages
        mov     r8, rcx
        mov     ecx, ALLOCATE_MAX_ADDRESS
        lea     r9, [rsp + 0x38]
        mov     rax, [bs]
        call    [rax + BS_ALLOCATE_PAGES]
        test    rax, rax
        jnz     .no
        mov     rax, [rsp + 0x38]
        test    rax, rax
        jz      .no
        test    eax, 0xFFF
        jnz     .back
        mov     rcx, [rsp + 0x30]
        shl     rcx, 12
        add     rcx, rax
        mov     rdx, 0x100000000
        cmp     rcx, rdx
        ja      .back
        clc
        jmp     .out
.back:
        mov     rcx, rax
        mov     rdx, [rsp + 0x30]
        mov     rax, [bs]
        call    [rax + BS_FREE_PAGES]
.no:
        stc
.out:
        UNFRAME

; path_for - EAX = 0 (the file) or 1 to 3 (a place): R8 = the partition's
; device path (as copied; none if it was not usable), then a media file path
; node, \EFI\GermOS\SEED.EFI or \EFI\GermOS\PLACE-A.EFI, -B or -C, then the
; end node (8.6).
path_for:
        mov     r9d, eax
        lea     rdi, [path_buf]
        mov     ecx, [dp_len]
        add     rdi, rcx
        test    r9d, r9d
        jnz     .place
        lea     rsi, [seed_node]
        mov     ecx, seed_node_len
        rep     movsb
        jmp     .end
.place:
        lea     rsi, [place_node]
        mov     ecx, place_node_len
        rep     movsb
        lea     eax, [r9d + 'A' - 1]
        mov     [rdi - place_node_len + place_letter_at], ax
.end:
        mov     dword [rdi], 0x0004FF7F ; the end of the whole path
        lea     r8, [path_buf]
        ret

; img_hash - img_sha = the SHA-256 of the buffer's img_len bytes.
img_hash:
        mov     rsi, [buf_ptr]
        mov     rcx, [img_len]
        lea     rdi, [img_sha]
        jmp     sha256

; ------------------------------------------------------- the partition -----

; dp_walk - the DeviceHandle's DevicePath copied into path_buf, node by node,
; each at least 4 bytes, all of them leaving NODE_ROOM; the last hard-drive
; node (type 4, subtype 1, 42 bytes) gives part_first and part_len. CF if it
; is not so (a path too long or broken is not used at all).
dp_walk:
        mov     dword [have_part], 0
        mov     dword [dp_len], 0
        mov     rsi, [dev_dp]
        test    rsi, rsi
        jz      .no
        lea     rdi, [path_buf]
        xor     edx, edx
.node:
        cmp     byte [rsi], 0x7F        ; an end node
        je      .end
        movzx   ecx, word [rsi + 2]
        cmp     ecx, 4
        jb      .broken
        lea     eax, [edx + ecx]
        cmp     eax, PATH_MAX - NODE_ROOM
        ja      .broken
        cmp     word [rsi], 0x0104      ; media, hard drive
        jne     .copy
        cmp     ecx, 42
        jb      .copy
        mov     rax, [rsi + 8]
        mov     [part_first], rax
        mov     rax, [rsi + 16]
        mov     [part_len], rax
        mov     dword [have_part], 1
.copy:
        add     edx, ecx
        rep     movsb
        jmp     .node
.end:
        mov     [dp_len], edx
        cmp     dword [have_part], 0
        je      .no
        clc
        ret
.broken:
        mov     dword [have_part], 0
        mov     dword [dp_len], 0
.no:
        stc
        ret

; bio_check - the BlockIo found: its media's blocks are 512 bytes, its
; alignment at most a page (every buffer here is page aligned), its length
; the hard-drive node's and more than the reserved sectors, its three calls
; there. Only then bio and media_id are set. CF otherwise.
bio_check:
        mov     rcx, [bio_found]
        test    rcx, rcx
        jz      .no
        mov     rax, [rcx + BIO_MEDIA]
        test    rax, rax
        jz      .no
        cmp     dword [rax + MEDIA_BLOCK_SIZE], SECTOR
        jne     .no
        cmp     dword [rax + MEDIA_IO_ALIGN], 4096
        ja      .no
        mov     rdx, [rax + MEDIA_LAST_BLOCK]
        inc     rdx
        cmp     rdx, [part_len]
        jne     .no
        cmp     rdx, RESERVED
        jbe     .no
        cmp     qword [rcx + BIO_READ], 0
        je      .no
        cmp     qword [rcx + BIO_WRITE], 0
        je      .no
        cmp     qword [rcx + BIO_FLUSH], 0
        je      .no
        mov     edx, [rax + MEDIA_ID]
        mov     [media_id], edx
        mov     [bio], rcx
        clc
        ret
.no:
        stc
        ret

; sector0_check - 7.1 on partition sector 0 (sec0): 0x55 0xAA, FAT32, 512
; bytes a sector, 8,192 reserved, hidden sectors the partition's first LBA,
; total sectors its length. CF otherwise.
sector0_check:
        lea     rsi, [sec0]
        cmp     word [rsi + 510], 0xAA55
        jne     .no
        mov     rax, 'FAT32   '
        cmp     [rsi + 82], rax
        jne     .no
        cmp     word [rsi + 11], SECTOR
        jne     .no
        cmp     word [rsi + 14], RESERVED
        jne     .no
        mov     eax, [rsi + 28]
        cmp     rax, [part_first]
        jne     .no
        mov     eax, [rsi + 32]
        cmp     rax, [part_len]
        jne     .no
        clc
        ret
.no:
        stc
        ret

; ------------------------------------------------------- the record --------

; copy_read - EDX = a copy (0 or 1), ECX = reads to try (1 or 2, the next at
; once): the copy into its memory. CF if every read failed: its memory is
; then zeros, not valid (7.2: a copy that cannot be read is not valid).
copy_read:
        FRAME
        mov     [rsp + 0x30], rdx
        mov     [rsp + 0x38], rcx
.try:
        mov     eax, [rsp + 0x30]
        call    copy_at
        mov     ecx, 1
        call    disk_read
        test    rax, rax
        jz      .out                    ; CF clear
        dec     dword [rsp + 0x38]
        jnz     .try
        mov     eax, [rsp + 0x30]
        call    copy_at
        mov     rdi, rsi
        mov     ecx, 512
        xor     eax, eax
        rep     stosb
        stc
.out:
        UNFRAME

; copy_at - EAX = a copy (0 or 1): EAX = its partition sector, RSI = its memory.
copy_at:
        mov     edx, eax
        shl     edx, 12
        lea     rsi, [copies]
        add     rsi, rdx
        lea     eax, [eax * 8 + REC0]
        ret

; zero_copy - EAX = a copy unreadable twice: 512 zero bytes written over it
; and read back (8.2 rule 2). CF, and held set, if the write or the read
; fails or it does not read back as zeros.
zero_copy:
        FRAME
        call    copy_at
        mov     [rsp + 0x30], rax
        lea     rsi, [zero_sector]
        call    disk_write
        test    rax, rax
        jnz     .held
        mov     rax, [rsp + 0x30]
        mov     ecx, 1
        lea     rsi, [scratch]
        call    disk_read
        test    rax, rax
        jnz     .held
        lea     rdi, [scratch]
        mov     ecx, 512
        xor     eax, eax
        repe    scasb
        jne     .held
        clc
        jmp     .out
.held:
        mov     dword [held], 1
        stc
.out:
        UNFRAME

; rec_valid - RSI = a copy's 512 bytes: CF clear when valid (7.2). Keeps RSI;
; clobbers RAX, RCX, RDX, RDI.
rec_valid:
        mov     rax, 'GERMSEED'
        cmp     [rsi], rax
        jne     .no
        cmp     dword [rsi + 8], 1
        jne     .no
        lea     rdi, [rsi + 64]
        mov     ecx, 444
        xor     eax, eax
        repe    scasb
        jne     .no
        mov     ecx, 508
        call    crc32
        cmp     eax, [rsi + REC_CRC]
        jne     .no
        cmp     dword [rsi + REC_SEQ], 0
        je      .no
        cmp     dword [rsi + REC_GOOD], 3
        ja      .no
        mov     eax, [rsi + REC_STATE]
        cmp     eax, 3
        ja      .no
        test    eax, eax
        jnz     .tried
        lea     rdi, [rsi + REC_TP]     ; settled: place, length and SHA-256 all zero
        mov     ecx, 40
        repe    scasb
        jne     .no
        clc
        ret
.tried:
        mov     eax, [rsi + REC_TP]
        cmp     eax, 1
        jb      .no
        cmp     eax, 3
        ja      .no
        cmp     eax, [rsi + REC_GOOD]
        je      .no
        mov     eax, [rsi + REC_TL]
        test    eax, eax
        jz      .no
        cmp     eax, CAPACITY
        ja      .no
        clc
        ret
.no:
        stc
        ret

; hdr_valid - RSI = a place's header, ECX = the place: CF clear when valid
; (7.3). Keeps RSI; clobbers RAX, RCX, RDX, RDI, R11.
hdr_valid:
        mov     r11d, ecx
        mov     rax, 'GERMPLAC'
        cmp     [rsi], rax
        jne     .no
        cmp     dword [rsi + 8], 1
        jne     .no
        cmp     [rsi + 12], r11d
        jne     .no
        mov     eax, [rsi + 16]
        test    eax, eax
        jz      .no
        cmp     eax, CAPACITY
        ja      .no
        lea     rdi, [rsi + 20]
        mov     ecx, 12
        xor     eax, eax
        repe    scasb
        jne     .no
        lea     rdi, [rsi + 64]
        mov     ecx, 444
        repe    scasb
        jne     .no
        mov     ecx, 508
        call    crc32
        cmp     eax, [rsi + 508]
        jne     .no
        clc
        ret
.no:
        stc
        ret

; rec_newest - 7.2's newest from the copies in memory: the valid one with the
; greater seq, copy 0 when equal. RSI = it, newest_idx its copy; CF (and
; newest_idx -1) when neither is valid. Clobbers RAX, RCX, RDX, RDI.
rec_newest:
        lea     rsi, [copies]
        call    rec_valid
        setnc   byte [valid0]
        lea     rsi, [copies + 4096]
        call    rec_valid
        setnc   byte [valid1]
        cmp     byte [valid0], 0
        je      .one
        cmp     byte [valid1], 0
        je      .zero
        mov     eax, [copies + REC_SEQ]
        cmp     eax, [copies + 4096 + REC_SEQ]
        jae     .zero
.one:
        cmp     byte [valid1], 0
        je      .none
        mov     dword [newest_idx], 1
        lea     rsi, [copies + 4096]
        clc
        ret
.zero:
        mov     dword [newest_idx], 0
        lea     rsi, [copies]
        clc
        ret
.none:
        mov     dword [newest_idx], -1
        stc
        ret

; seq_now - EAX = the newest valid copy's seq (8.3's SEQ); CF when no copy was
; read or none is valid ('-').
seq_now:
        cmp     dword [read_done], 0
        je      .none
        call    rec_newest
        jc      .none
        mov     eax, [rsi + REC_SEQ]
        clc
        ret
.none:
        stc
        ret

; rec_build - ECX = a state: recnew = the newest with seq one more (0xFFFFFFFF
; becomes 0, never valid) and that state, its CRC. EAX = the sector of the
; copy that is not the newest, EDX = that copy. No newest: EAX = 0xFFFFFFFF,
; a sector disk_write refuses.
rec_build:
        mov     r11d, ecx
        call    rec_newest
        jc      .none
        lea     rdi, [recnew]
        mov     ecx, 512
        rep     movsb
        inc     dword [recnew + REC_SEQ]
        mov     [recnew + REC_STATE], r11d
        lea     rsi, [recnew]
        mov     ecx, 508
        call    crc32
        mov     [recnew + REC_CRC], eax
        mov     edx, 1
        cmp     dword [newest_idx], 0
        je      .at
        xor     edx, edx
.at:
        lea     eax, [edx * 8 + REC0]
        ret
.none:
        mov     eax, 0xFFFFFFFF
        xor     edx, edx
        ret

; rec_commit - EDX = a copy just written: recnew is now its memory too.
rec_commit:
        mov     eax, edx
        call    copy_at
        mov     rdi, rsi
        lea     rsi, [recnew]
        mov     ecx, 512
        rep     movsb
        ret

; ------------------------------------------------------- the disk ----------

; disk_read - EAX = the first partition sector, ECX = how many (1 to 2,048),
; RSI = the buffer: one ReadBlocks, only inside the partition. RAX =
; EFI_STATUS (EFI_INVALID_PARAMETER outside, or with no BlockIo).
disk_read:
        FRAME
        mov     r8d, eax
        mov     r9d, ecx
        mov     rax, EFI_INVALID_PARAMETER
        cmp     qword [bio], 0
        je      .out
        test    r9d, r9d
        jz      .out
        cmp     r9d, BUF_PAGES * 8
        ja      .out
        lea     rdx, [r8 + r9]
        cmp     rdx, [part_len]
        ja      .out
%ifdef PLANT_FAULTS
        mov     [rsp + 0x30], r8
        mov     [rsp + 0x38], r9
        mov     [rsp + 0x40], rsi
        mov     ecx, 1
        call    plant_before
        jc      .out
%endif
        mov     rcx, [bio]
        mov     edx, [media_id]
        shl     r9, 9
        mov     [rsp + 0x20], rsi
        call    [rcx + BIO_READ]
%ifdef PLANT_FAULTS
        test    rax, rax
        jnz     .out
        mov     r8, [rsp + 0x30]
        mov     r9, [rsp + 0x38]
        mov     rsi, [rsp + 0x40]
        mov     ecx, 1
        call    plant_after
        xor     eax, eax
%endif
.out:
        UNFRAME

; disk_write - EAX = a partition sector, RSI = 512 bytes: the chooser's only
; WriteBlocks. The bound, checked before every write: the chooser is not held
; (8.2 rule 2); the sector is a record copy, 1,024 or 1,032, or the header of
; the record's try place, 2,048 times try_place (1 to 3; 0 when the newest is
; settled or failed); and it lies inside the partition. Anything else is
; EFI_WRITE_PROTECTED, and WriteBlocks is never called. RAX = EFI_STATUS.
disk_write:
        FRAME
        mov     r8d, eax
        mov     rax, EFI_WRITE_PROTECTED
        cmp     dword [held], 0
        jne     .out
        cmp     r8d, REC0
        je      .bound
        cmp     r8d, REC1
        je      .bound
        mov     ecx, [try_place]
        cmp     ecx, 1
        jb      .out
        cmp     ecx, 3
        ja      .out
        shl     ecx, 11
        cmp     r8d, ecx
        jne     .out
.bound:
        lea     rdx, [r8 + 1]
        cmp     rdx, [part_len]
        ja      .out
        cmp     qword [bio], 0
        je      .out
%ifdef PLANT_FAULTS
        mov     [rsp + 0x30], r8
        mov     [rsp + 0x40], rsi
        mov     r9d, 1
        mov     ecx, 2
        call    plant_before
        jc      .out
%endif
        mov     rcx, [bio]
        mov     edx, [media_id]
        mov     r9d, SECTOR
        mov     [rsp + 0x20], rsi
        call    [rcx + BIO_WRITE]
%ifdef PLANT_FAULTS
        test    rax, rax
        jnz     .out
        mov     r8, [rsp + 0x30]
        mov     r9d, 1
        mov     rsi, [rsp + 0x40]
        mov     ecx, 2
        call    plant_after
        xor     eax, eax
%endif
.out:
        UNFRAME

; disk_flush - the partition's FlushBlocks. RAX = EFI_STATUS.
disk_flush:
        FRAME
        mov     rax, EFI_UNSUPPORTED
        cmp     qword [bio], 0
        je      .out
%ifdef PLANT_FAULTS
        mov     ecx, 3
        call    plant_before
        jc      .out
%endif
        mov     rcx, [bio]
        call    [rcx + BIO_FLUSH]
.out:
        UNFRAME

; ------------------------------------------------------- the watchdog ------

; pci_read - ECX = an offset in 00:1f.0's config space: EAX = its dword.
; Clobbers RDX.
pci_read:
        mov     eax, LPC_CFG
        or      eax, ecx
        mov     dx, 0xCF8
        out     dx, eax
        mov     dx, 0xCFC
        in      eax, dx
        ret

; tco_find - 8.5: Intel's LPC bridge at 00:1f.0: PMBASE (config 0x40 and
; 0xFF80), TCOBASE = PMBASE + 0x60, RCBA (config 0xF0 and 0xFFFFC000 when bit
; 0 is set). tco_base 0: no watchdog; rcba 0: none to reach NO_REBOOT by.
tco_find:
        mov     dword [tco_base], 0
        mov     dword [pm_base], 0
        mov     dword [rcba], 0
        xor     ecx, ecx
        call    pci_read
        cmp     ax, 0x8086
        jne     .out
        mov     ecx, 0x40
        call    pci_read
        and     eax, 0xFF80
        jz      .out
        mov     [pm_base], eax
        add     eax, 0x60
        mov     [tco_base], eax
        mov     ecx, 0xF0
        call    pci_read
        test    eax, 1
        jz      .out
        and     eax, 0xFFFFC000
        mov     [rcba], eax
.out:
        ret

; tco_halt - 8.5 "Halt": TCO1_CNT bit 11 set, bit 8 written as 0.
tco_halt:
        mov     edx, [tco_base]
        test    edx, edx
        jz      .out
        add     edx, TCO1_CNT
        in      ax, dx
        and     ax, 0xFEFF
        or      ax, 0x0800
        out     dx, ax
.out:
        ret

; tco_clear - 8.5 "Clear the evidence", rule 4 only: 0x0002, then 0x0004, to
; TCO2_STS, 0x0008 to TCO1_STS; then halted.
tco_clear:
        mov     edx, [tco_base]
        test    edx, edx
        jz      .out
        add     edx, TCO2_STS
        mov     ax, 0x0002
        out     dx, ax
        mov     ax, 0x0004
        out     dx, ax
        mov     edx, [tco_base]
        add     edx, TCO1_STS
        mov     ax, 0x0008
        out     dx, ax
        call    tco_halt
.out:
        ret

; tco_arm - 8.5 "Arm", rule 7 only, with 100: halted first; NO_REBOOT cleared
; and read back (no RCBA, RCBA not mapped to itself by the firmware, or the
; bit stays set: locked, and the try goes on with the timer halted); TCO_EN
; cleared; TCO_TMR 100; the evidence written off (TCO1_STS 0x0008, TCO2_STS
; 0x0002 then 0x0004); reloaded; let go (TCO1_CNT bits 11 and 8 cleared).
tco_arm:
        cmp     dword [tco_base], 0
        je      .out                    ; no watchdog: the try goes on without it
        call    tco_halt
        mov     edi, [rcba]
        test    edi, edi
        jz      .out
        add     edi, GCS
        call    mmio_mapped
        jc      .out
        mov     eax, [rdi]
        and     eax, ~0x20
        mov     [rdi], eax
        mov     eax, [rdi]
        test    eax, 0x20
        jnz     .out
        mov     edx, [pm_base]
        add     edx, SMI_EN
        in      eax, dx
        and     eax, ~0x2000
        out     dx, eax
        mov     edx, [tco_base]
        add     edx, TCO_TMR
        mov     ax, TCO_ARM_VALUE
        out     dx, ax
        mov     edx, [tco_base]
        add     edx, TCO1_STS
        mov     ax, 0x0008
        out     dx, ax
        mov     edx, [tco_base]
        add     edx, TCO2_STS
        mov     ax, 0x0002
        out     dx, ax
        mov     ax, 0x0004
        out     dx, ax
        mov     edx, [tco_base]
        add     edx, TCO_RLD
        mov     ax, 1
        out     dx, ax
        mov     edx, [tco_base]
        add     edx, TCO1_CNT
        in      ax, dx
        and     ax, 0xF6FF
        out     dx, ax
.out:
        ret

; mmio_mapped - RDI = an address: CF clear when the firmware's page tables
; (four levels) map it to itself, present and writable at every level, as
; UEFI's identity map should; CF otherwise (five-level paging is not walked).
; Nothing here can fault on a register the firmware left unmapped.
; Clobbers RAX, RCX, RDX, R8, R9, R10.
mmio_mapped:
        mov     rax, cr4
        test    eax, 1 << 12
        jnz     .no
        mov     rdx, 0x000FFFFFFFFFF000
        mov     rax, cr3
        and     rax, rdx
        mov     ecx, 39
.level:
        mov     r8, rdi
        shr     r8, cl
        and     r8d, 511
        mov     rax, [rax + r8 * 8]
        test    al, 1
        jz      .no
        test    al, 2
        jz      .no
        cmp     ecx, 12
        je      .frame
        cmp     ecx, 39
        je      .down
        test    al, 0x80
        jnz     .large
.down:
        and     rax, rdx
        sub     ecx, 9
        jmp     .level
.large:
        mov     r9, -1
        shl     r9, cl
        and     r9, rdx                 ; the frame's bits, CL to 51
        jmp     .same
.frame:
        mov     r9, rdx
.same:
        and     rax, r9
        mov     r10, rdi
        and     r10, r9
        cmp     rax, r10
        jne     .no
        clc
        ret
.no:
        stc
        ret

; ------------------------------------------------------- COM1 --------------

; serial_init - 8.1: COM1 as the seed sets it: divisor 1, 8N1, FIFO 0xC7,
; MCR 0x03, no interrupts.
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

; serial_putc - AL out on COM1 once the transmitter is empty, or after
; THRE_POLLS reads of the line status all the same. Clobbers RCX, RDX, AH.
serial_putc:
        mov     ah, al
        mov     ecx, THRE_POLLS
        mov     dx, COM1 + 5
.wait:
        in      al, dx
        test    al, 0x20
        jnz     .send
        dec     ecx
        jnz     .wait
.send:
        mov     al, ah
        mov     dx, COM1
        out     dx, al
        ret

; serial_puts - RSI = a NUL-terminated string. Clobbers RAX, RCX, RDX, RSI.
serial_puts:
        mov     al, [rsi]
        test    al, al
        jz      .done
        call    serial_putc
        inc     rsi
        jmp     serial_puts
.done:
        ret

; serial_hex8 - EAX as 8 lowercase hex digits. Clobbers RAX, RCX, RDX.
serial_hex8:
        push    rbx
        push    rdi
        mov     ebx, eax
        mov     edi, 8
.digit:
        rol     ebx, 4
        mov     eax, ebx
        and     eax, 15
        add     al, '0'
        cmp     al, '9'
        jbe     .put
        add     al, 'a' - '0' - 10
.put:
        call    serial_putc
        dec     edi
        jnz     .digit
        pop     rdi
        pop     rbx
        ret

; say_line - 8.3: EAX = what (0 file, 1 a, 2 b, 3 c, 4 none), EDX = try,
; ECX = the why (1 to 9): "chooser: start WHAT try TRY seq SEQ why WHY", CR LF.
say_line:
        mov     r9d, eax
        mov     r10d, edx
        mov     r11d, ecx
        lea     rsi, [s_start]
        call    serial_puts
        imul    eax, r9d, 5
        lea     rsi, [what_names]
        add     rsi, rax
        call    serial_puts
        lea     rsi, [s_try]
        call    serial_puts
        lea     rsi, [s_yes]
        test    r10d, r10d
        jnz     .try
        lea     rsi, [s_no]
.try:
        call    serial_puts
        lea     rsi, [s_seq]
        call    serial_puts
        call    seq_now
        jc      .dash
        call    serial_hex8
        jmp     .why
.dash:
        mov     al, '-'
        call    serial_putc
.why:
        lea     rsi, [s_why]
        call    serial_puts
        lea     eax, [r11d - 1]
        shl     eax, 3
        lea     rsi, [why_names]
        add     rsi, rax
        call    serial_puts
        lea     rsi, [s_crlf]
        call    serial_puts
        ret

%ifdef SHOW_FLUSH
; say_flush - test build only (8.3): "chooser: flush S", S = RAX in 16
; lowercase hex digits, CR LF.
say_flush:
        push    rbx
        mov     rbx, rax
        lea     rsi, [s_flush]
        call    serial_puts
        mov     rax, rbx
        shr     rax, 32
        call    serial_hex8
        mov     eax, ebx
        call    serial_hex8
        lea     rsi, [s_crlf]
        call    serial_puts
        pop     rbx
        ret
%endif

; ------------------------------------------------------- CRC-32, SHA-256 ---

; crc32 - RSI = bytes, ECX = how many: EAX = their CRC-32 (reflected
; 0xEDB88320, start 0xFFFFFFFF, final NOT). Keeps RSI; clobbers RCX, RDX.
crc32:
        push    rsi
        mov     eax, 0xFFFFFFFF
        test    ecx, ecx
        jz      .done
.byte:
        xor     al, [rsi]
        inc     rsi
        mov     edx, 8
.bit:
        shr     eax, 1
        jnc     .next
        xor     eax, 0xEDB88320
.next:
        dec     edx
        jnz     .bit
        dec     ecx
        jnz     .byte
.done:
        not     eax
        pop     rsi
        ret

; sha256 - RSI = the bytes, RCX = how many, RDI = 32 bytes for the digest.
; FIPS 180-4, as stage8/loader.asm's. Keeps the callee-saved registers;
; clobbers RAX, RCX, RDX, RSI, RDI, R8-R11.
sha256:
        push    rbx
        push    rbp
        push    r12
        push    r13
        push    r14
        push    r15
        mov     r12, rsi
        mov     r13, rcx
        mov     r14, rdi
        mov     r15, rcx
        lea     rsi, [sha_init]
        lea     rdi, [sha_state]
        mov     ecx, 8
        rep     movsd
.blocks:
        cmp     r13, 64
        jb      .tail
        mov     rsi, r12
        call    sha256_block
        add     r12, 64
        sub     r13, 64
        jmp     .blocks
.tail:
        lea     rdi, [sha_tail]
        mov     ecx, 16
        xor     eax, eax
        rep     stosq
        lea     rdi, [sha_tail]
        mov     rsi, r12
        mov     rcx, r13
        rep     movsb
        mov     byte [rdi], 0x80
        mov     rax, r15
        shl     rax, 3
        bswap   rax
        mov     edx, 64
        cmp     r13, 56
        jb      .one_block
        mov     edx, 128
.one_block:
        lea     rdi, [sha_tail]
        mov     [rdi + rdx - 8], rax
        lea     rsi, [sha_tail]
        call    sha256_block
        cmp     edx, 64
        je      .digest
        lea     rsi, [sha_tail + 64]
        call    sha256_block
.digest:
        lea     rsi, [sha_state]
        mov     rdi, r14
        mov     ecx, 8
.out:
        lodsd
        bswap   eax
        stosd
        dec     ecx
        jnz     .out
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbp
        pop     rbx
        ret

; sha256_block - RSI = one 64-byte block, folded into sha_state. Keeps RDX
; and the callee-saved registers.
sha256_block:
        push    rbx
        push    rbp
        push    r12
        push    r13
        push    r14
        push    r15
        push    rdx
        lea     rdi, [sha_w]
        mov     ecx, 16
.load:
        lodsd
        bswap   eax
        stosd
        dec     ecx
        jnz     .load
        mov     ecx, 16
        lea     rdi, [sha_w]
.schedule:
        mov     eax, [rdi + rcx * 4 - 8]
        mov     edx, eax
        ror     edx, 17
        mov     ebx, eax
        ror     ebx, 19
        xor     edx, ebx
        shr     eax, 10
        xor     edx, eax
        mov     eax, [rdi + rcx * 4 - 60]
        mov     ebx, eax
        ror     ebx, 7
        mov     ebp, eax
        ror     ebp, 18
        xor     ebx, ebp
        shr     eax, 3
        xor     ebx, eax
        add     edx, ebx
        add     edx, [rdi + rcx * 4 - 28]
        add     edx, [rdi + rcx * 4 - 64]
        mov     [rdi + rcx * 4], edx
        inc     ecx
        cmp     ecx, 64
        jb      .schedule
        lea     rbx, [sha_state]
        mov     r8d, [rbx]
        mov     r9d, [rbx + 4]
        mov     r10d, [rbx + 8]
        mov     r11d, [rbx + 12]
        mov     r12d, [rbx + 16]
        mov     r13d, [rbx + 20]
        mov     r14d, [rbx + 24]
        mov     r15d, [rbx + 28]
        xor     ecx, ecx
        lea     rsi, [sha_w]
        lea     rdi, [sha_k]
.round:
        mov     eax, r12d
        ror     eax, 6
        mov     edx, r12d
        ror     edx, 11
        xor     eax, edx
        mov     edx, r12d
        ror     edx, 25
        xor     eax, edx
        mov     edx, r12d
        and     edx, r13d
        mov     ebp, r12d
        not     ebp
        and     ebp, r14d
        xor     edx, ebp
        add     eax, edx
        add     eax, r15d
        add     eax, [rdi + rcx * 4]
        add     eax, [rsi + rcx * 4]
        mov     edx, r8d
        ror     edx, 2
        mov     ebp, r8d
        ror     ebp, 13
        xor     edx, ebp
        mov     ebp, r8d
        ror     ebp, 22
        xor     edx, ebp
        mov     ebp, r8d
        and     ebp, r9d
        mov     ebx, r8d
        and     ebx, r10d
        xor     ebp, ebx
        mov     ebx, r9d
        and     ebx, r10d
        xor     ebp, ebx
        add     edx, ebp
        mov     r15d, r14d
        mov     r14d, r13d
        mov     r13d, r12d
        mov     r12d, r11d
        add     r12d, eax
        mov     r11d, r10d
        mov     r10d, r9d
        mov     r9d, r8d
        mov     r8d, eax
        add     r8d, edx
        inc     ecx
        cmp     ecx, 64
        jb      .round
        lea     rbx, [sha_state]
        add     [rbx], r8d
        add     [rbx + 4], r9d
        add     [rbx + 8], r10d
        add     [rbx + 12], r11d
        add     [rbx + 16], r12d
        add     [rbx + 20], r13d
        add     [rbx + 24], r14d
        add     [rbx + 28], r15d
        pop     rdx
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbp
        pop     rbx
        ret

%ifdef PLANT_FAULTS
; ------------------------------------------------------- test build only ---
; PLANT_FAULTS (stage9/test-seeds.md): the table at plant_table, filled in by
; the twin's checker. ECX = 1 ReadBlocks, 2 WriteBlocks, 3 FlushBlocks;
; R8 = the first sector, R9 = how many; RSI = the buffer. Keeps R8, R9, RSI.

; plant_before - before the firmware's call: CF and RAX = the planted answer
; when the call is not to reach the firmware (kind 1 unreadable, 2 its first
; read fails, 3 unwritable: EFI_DEVICE_ERROR; 4 lost: EFI_SUCCESS, nothing
; written; 5: every flush EFI_DEVICE_ERROR).
plant_before:
        push    rbx
        push    rdi
        lea     rdi, [plant_table]
        mov     ebx, [rdi + 8]
        cmp     ebx, PLANT_MAX
        jbe     .count
        mov     ebx, PLANT_MAX
.count:
        xor     r10d, r10d
.each:
        cmp     r10d, ebx
        jae     .pass
        mov     eax, [rdi + r10 * 8 + 16]       ; its sector
        mov     r11d, [rdi + r10 * 8 + 20]      ; its kind
        cmp     ecx, 3
        jne     .ranged
        cmp     r11d, 5
        je      .error
        jmp     .next
.ranged:
        cmp     rax, r8
        jb      .next
        lea     rdx, [r8 + r9]
        cmp     rax, rdx
        jae     .next
        cmp     ecx, 1
        jne     .write
        cmp     r11d, 1
        je      .error
        cmp     r11d, 2
        jne     .next
        mov     dword [rdi + r10 * 8 + 20], 0   ; its first read failed: later ones read
        jmp     .error
.write:
        cmp     r11d, 3
        je      .error
        cmp     r11d, 4
        jne     .next
        xor     eax, eax
        jmp     .caught
.next:
        inc     r10d
        jmp     .each
.error:
        mov     rax, EFI_DEVICE_ERROR
.caught:
        pop     rdi
        pop     rbx
        stc
        ret
.pass:
        pop     rdi
        pop     rbx
        clc
        ret

; plant_after - after a call that succeeded: a read turns over byte N of each
; sector of kind 0x10000 + N in its range; a write makes each sector of kind 1
; in its range readable.
plant_after:
        push    rbx
        push    rdi
        lea     rdi, [plant_table]
        mov     ebx, [rdi + 8]
        cmp     ebx, PLANT_MAX
        jbe     .count
        mov     ebx, PLANT_MAX
.count:
        xor     r10d, r10d
.each:
        cmp     r10d, ebx
        jae     .done
        mov     eax, [rdi + r10 * 8 + 16]
        mov     r11d, [rdi + r10 * 8 + 20]
        cmp     rax, r8
        jb      .next
        lea     rdx, [r8 + r9]
        cmp     rax, rdx
        jae     .next
        cmp     ecx, 2
        jne     .read
        cmp     r11d, 1
        jne     .next
        mov     dword [rdi + r10 * 8 + 20], 0
        jmp     .next
.read:
        sub     r11d, 0x10000
        jb      .next
        cmp     r11d, SECTOR
        jae     .next
        sub     rax, r8
        shl     rax, 9
        add     rax, r11
        xor     byte [rsi + rax], 0xFF
.next:
        inc     r10d
        jmp     .each
.done:
        pop     rdi
        pop     rbx
        ret
%endif

        align   FILE_ALIGN, db 0
text_size       equ     $ - text_start

; ===========================================================================
; .reloc - one block, two padding entries (IMAGE_REL_BASED_ABSOLUTE): nothing
; to fix, as nothing holds an absolute address, but the firmware sees an image
; it may move (8.1).
reloc_start:
        dd      text_start              ; the block's page
        dd      12                      ; its size: the 8-byte head and two entries
        dw      0, 0
reloc_size      equ     $ - reloc_start
        align   FILE_ALIGN, db 0
reloc_raw_size  equ     $ - reloc_start

; ===========================================================================
; .data - constants, and (PLANT_FAULTS only) the fault table.
data_start:

guid_loaded_image:
        dd      0x5B1B31A1
        dw      0x9562, 0x11D2
        db      0x8E, 0x3F, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B
guid_device_path:
        dd      0x09576E91
        dw      0x6D3F, 0x11D2
        db      0x8E, 0x39, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B
guid_block_io:
        dd      0x964E5B21
        dw      0x6459, 0x11D2
        db      0x8E, 0x39, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B
guid_sfs:
        dd      0x964E5B22
        dw      0x6459, 0x11D2
        db      0x8E, 0x39, 0x00, 0xA0, 0xC9, 0x69, 0x72, 0x3B
guid_handoff:                           ; 8.7: a0e320c5-7fa1-4be7-924e-eb16e80d738d
        dd      0xA0E320C5
        dw      0x7FA1, 0x4BE7
        db      0x92, 0x4E, 0xEB, 0x16, 0xE8, 0x0D, 0x73, 0x8D

seed_node:                              ; media, file path: \EFI\GermOS\SEED.EFI
        db      4, 4
        dw      seed_node_len
        dw      __utf16__('\EFI\GermOS\SEED.EFI'), 0
seed_node_len   equ     $ - seed_node
place_node:                             ; \EFI\GermOS\PLACE-A.EFI, the letter set per place
        db      4, 4
        dw      place_node_len
        dw      __utf16__('\EFI\GermOS\PLACE-')
place_letter:
        dw      'A'
        dw      __utf16__('.EFI'), 0
place_node_len  equ     $ - place_node
place_letter_at equ     place_letter - place_node

s_start:        db      'chooser: start ', 0
s_try:          db      ' try ', 0
s_yes:          db      'yes', 0
s_no:           db      'no', 0
s_seq:          db      ' seq ', 0
s_why:          db      ' why ', 0
s_crlf:         db      13, 10, 0
what_names:                             ; 5 bytes each, by 8.3's WHAT
        NAME5   'file'
        NAME5   'a'
        NAME5   'b'
        NAME5   'c'
        NAME5   'none'
why_names:                              ; 8 bytes each, by 8.7's why, from 1
        NAME8   'good'
        NAME8   'record'
        NAME8   'check'
        NAME8   'try'
        NAME8   'tryfail'
        NAME8   'note'
        NAME8   'load'
        NAME8   'trying'
        NAME8   'own'
%ifdef SHOW_FLUSH
s_flush:        db      'chooser: flush ', 0
%endif

        align   4, db 0
sha_k:
        dd 0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5
        dd 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174
        dd 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da
        dd 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967
        dd 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85
        dd 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070
        dd 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3
        dd 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
sha_init:
        dd 0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19

%ifdef PLANT_FAULTS
        align   8, db 0
plant_table:                            ; test-seeds.md: the mark, u32 count, u32 0, 8 pairs
        db      'GERMPLNT'
        dd      0, 0
        times   PLANT_MAX dd 0, 0
%endif

        align   FILE_ALIGN, db 0
data_raw_end:
data_raw_size   equ     data_raw_end - data_start

; ===========================================================================
; BSS: reserved with ABSOLUTE, zero-filled by the loader, not in the file.
absolute data_raw_end
bss_start:
        alignb  4096                    ; every disk buffer page aligned (IoAlign <= 4096)
sec0:           resb    4096            ; partition sector 0
copies:         resb    2 * 4096        ; the record's copies, 0 then 1, as last read or written
recnew:         resb    4096            ; a record about to be written
hdr:            resb    4096            ; a place's header
scratch:        resb    4096            ; a zeroed copy read back
zero_sector:    resb    4096            ; 512 zero bytes written over a copy or a header; never written
path_buf:       resb    PATH_MAX        ; the partition's device path, a file node, the end
        alignb  8
image_handle:   resq    1
bs:             resq    1
li:             resq    1               ; the chooser's LoadedImage
dev_handle:     resq    1
dev_dp:         resq    1
bio_found:      resq    1
bio:            resq    1               ; the partition's BlockIo, once bio_check passed
sfs:            resq    1
root:           resq    1
file:           resq    1
child:          resq    1               ; the image last loaded, until unloaded
part_first:     resq    1               ; the last hard-drive node's first LBA
part_len:       resq    1               ; and its length in sectors
buf_ptr:        resq    1               ; the seed's 256 pages
img_len:        resq    1               ; the bytes in them
hand_page:      resq    1               ; the handoff's page
range_lo:       resq    1               ; 8.6: the stripped image's range
range_hi:       resq    1
moved:          resq    MOVES_MAX       ; buffers buf_move keeps until one fits
img_sha:        resb    32
sha_state:      resd    8
sha_w:          resd    64
sha_tail:       resb    128
media_id:       resd    1
dp_len:         resd    1
have_part:      resd    1
read_done:      resd    1               ; rule 2 ran: SEQ is a copy's, not '-'
held:           resd    1               ; rule 2: a zeroing failed; nothing more is written
try_place:      resd    1               ; the newest's try place for try and trying, else 0
newest_idx:     resd    1
range_set:      resd    1
moved_n:        resd    1
tco_base:       resd    1
pm_base:        resd    1
rcba:           resd    1
valid0:         resb    1
valid1:         resb    1
        alignb  16
bss_end:

bss_size        equ     bss_end - bss_start
data_virt_size  equ     bss_end - data_start
image_size      equ     ((bss_end - $$) + SECT_ALIGN - 1) & ~(SECT_ALIGN - 1)
