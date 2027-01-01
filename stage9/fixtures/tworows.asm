; ============================================================================
; stage9/fixtures/tworows.asm - ring 9b: an app that redraws two rows far
; apart together (the orchestrator's rulings 37 (b) and 51,
; stage9/rulings-9b.md).
;
; At every step it counts one more and draws the count, as 8 lowercase hex
; digits three times over (24 cells), at the panel's first row and again at
; its last row (panel_size's rows - 1), both from column 1. So after any
; whole step the two rows hold the same count; a look whose copy is not made
; in one go between two steps (HANDS.md 5.2) shows two counts.
;
; Each step lasts at least 11 ms (ticks_ms), more than the loader's 10 ms
; between steps, so a step runs in every main-loop turn while it runs: a
; look, one row a turn, then spans one step for each row it sends, and a
; look read row by row at send time would show the last row some 62 counts
; past the first, never by chance the same. The budget is 50 ms (GLASS.md).
;
; Written to GLASS.md's callback contract, as stage6/echo.asm is: flat,
; bits 64, position independent, the 16-byte header of four u32 offsets
; first, RDI = the service table at init, every callback returning with ret,
; the callee-saved registers kept as found. The hands gate installs it in
; the home store as "tworows".
;
; Built with:  nasm -f bin stage9/fixtures/tworows.asm -o stage9/fixtures/tworows.bin
; ============================================================================

bits 64
default rel

%define SVC_DRAW_TEXT     8
%define SVC_PANEL_SIZE    16
%define SVC_TICKS_MS      24
%define WIDTH             24
%define STEP_MS           11

header:
        dd      init, step, key, exit

; init(services) - keeps the table and the panel's last row, draws count 0.
init:
        push    rbx
        push    r12
        mov     [table], rdi
        mov     r12, rdi
        call    [r12 + SVC_PANEL_SIZE]
        shr     rax, 32
        dec     eax
        mov     [last], eax
        mov     dword [count], 0
        call    draw
        pop     r12
        pop     rbx
        ret

; step() - one more, both rows drawn again, then held until STEP_MS have
; passed since the step began.
step:
        push    rbx
        push    r12
        mov     r12, [table]
        call    [r12 + SVC_TICKS_MS]
        mov     rbx, rax
        inc     dword [count]
        call    draw
.hold:
        mov     r12, [table]
        call    [r12 + SVC_TICKS_MS]
        sub     rax, rbx
        cmp     rax, STEP_MS
        jb      .hold
        pop     r12
        pop     rbx
        ret

; key(byte) - nothing.
key:
        ret

; exit() - the loader clears the panel.
exit:
        ret

; draw - the count as 8 hex digits, three times, at the panel's first and
; last rows, column 1, through draw_text. Clobbers the caller-saved
; registers and R12, which its callers keep.
draw:
        lea     rdi, [line]
        mov     r8d, 3
.copy:
        mov     edx, [count]
        mov     ecx, 8
.digit:
        rol     edx, 4
        mov     eax, edx
        and     eax, 15
        cmp     eax, 10
        jb      .dec
        add     eax, 'a' - 10 - '0'
.dec:   add     eax, '0'
        stosb
        dec     ecx
        jnz     .digit
        dec     r8d
        jnz     .copy
        mov     r12, [table]
        xor     edi, edi
        mov     esi, 1
        lea     rdx, [line]
        mov     ecx, WIDTH
        call    [r12 + SVC_DRAW_TEXT]
        mov     edi, [last]
        mov     esi, 1
        lea     rdx, [line]
        mov     ecx, WIDTH
        call    [r12 + SVC_DRAW_TEXT]
        ret

        align   8
table:          dq      0
count:          dd      0
last:           dd      0
line:           times   WIDTH db '0'
