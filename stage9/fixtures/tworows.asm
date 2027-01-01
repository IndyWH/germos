; ============================================================================
; stage9/fixtures/tworows.asm - ring 9b item 2: an app that redraws two rows
; together (the orchestrator's ruling 37 (b), stage9/rulings-9b.md).
;
; At every step it turns one letter over, 'A' to 'B' and back, and draws it
; 24 times at panel row 1 and again at panel row 2, both from column 1. So
; after any whole step the two rows hold the same letter; a look whose copy
; is not made in one go between two steps (HANDS.md 5.2) can show one row of
; each. The hands gate installs it in the home store as "tworows".
;
; Written to GLASS.md's callback contract, as stage6/echo.asm is: flat,
; bits 64, position independent, the 16-byte header of four u32 offsets
; first, RDI = the service table at init, every callback returning with ret,
; the callee-saved registers kept as found.
;
; Built with:  nasm -f bin stage9/fixtures/tworows.asm -o stage9/fixtures/tworows.bin
; ============================================================================

bits 64
default rel

%define SVC_DRAW_TEXT     8
%define WIDTH             24

header:
        dd      init, step, key, exit

; init(services) - keeps the table, draws both rows with 'A'.
init:
        push    rbx
        push    r12
        mov     [table], rdi
        mov     byte [letter], 'A'
        call    draw
        pop     r12
        pop     rbx
        ret

; step() - the letter turned over, both rows drawn again.
step:
        push    rbx
        push    r12
        xor     byte [letter], 'A' ^ 'B'
        call    draw
        pop     r12
        pop     rbx
        ret

; key(byte) - nothing.
key:
        ret

; exit() - the loader clears the panel.
exit:
        ret

; draw - WIDTH copies of the letter at rows 1 and 2, column 1, through
; draw_text. Clobbers the caller-saved registers only.
draw:
        mov     al, [letter]
        lea     rdi, [line]
        mov     ecx, WIDTH
        rep     stosb
        mov     r12, [table]
        mov     edi, 1
        mov     esi, 1
        lea     rdx, [line]
        mov     ecx, WIDTH
        call    [r12 + SVC_DRAW_TEXT]
        mov     edi, 2
        mov     esi, 1
        lea     rdx, [line]
        mov     ecx, WIDTH
        call    [r12 + SVC_DRAW_TEXT]
        ret

        align   8
table:          dq      0
letter:         db      'A'
line:           times   WIDTH db 'A'
