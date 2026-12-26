; English text engine for Bubblegum Crisis: Crime Wave (PC-98). Assembled at cs:3500 of the game's program (segment 0300h).
; New codes in text:  E5 .. E5 = half-width letters (ASCII) in between;  E6 lo hi = "print bank string number n here",
; E7 n = the same for numbers below 256, for the 3-byte slots.
; A script slot keeps its size, so no jump address in any script changes. The bank lives at BANK:0, loaded at start-up.
; Bank: per string 4 bytes (paragraph from BANK, length of the slot in the script counted from the E6/E7), then the strings,
; each starting on a paragraph and ending in 00.
        bits 16
        org 3500h
BANK    equ 2000h
        jmp near start          ; 3500  (jump at cs:0100 comes here)
        jmp near getal          ; 3503
        jmp near getdl          ; 3506
        jmp near newcode        ; 3509  (al >= D3)
BANKSEC dw 0                    ; 350C  sectors of 256 bytes to load
BANKTRK db 115                  ; 350E  first track of the bank (disk in drive 1)
        db 0
bseg    dw BANK
back    dw 0
hx      dw 0

start:  sti
        mov ax, BANK
        mov es, ax
        mov cl, [cs:BANKTRK]
        mov si, [cs:BANKSEC]
        xor bp, bp
.trk:   or si, si
        jz .done
        mov bx, 26              ; a track at a time
        cmp si, bx
        jae .n
        mov bx, si
.n:     sub si, bx
        xchg bh, bl             ; sectors -> bytes
.try:   push cx
        push si
        push bx
        push bp
        push es
        mov dh, cl
        and dh, 1               ; head
        shr cl, 1               ; cylinder
        mov ch, 1               ; 256-byte sectors
        mov dl, 1
        mov ax, 0D690h          ; same read command and drive as the game's own loader
        int 1Bh
        pop es
        pop bp
        pop bx
        pop si
        pop cx
        jc .try
        inc cl
        mov ax, es              ; next 1A00h bytes
        add ax, 1A0h
        mov dx, ax              ; a disk read must not cross a 64 KB line (the disk hardware can't):
        and dx, 0FFFh           ; nine tracks per 64 KB, then on to the next one (build.py: CHUNK)
        cmp dx, 1000h-1A0h
        jbe .fits
        or ax, 0FFFh
        inc ax
.fits:  mov es, ax
        jmp .trk
.done:  push cs                 ; as the boot sector left it: nothing in the start-up code uses the old values
        pop es
        jmp near 151Eh

; next text byte. di >= 9000h: the script (game's own segment); below: the bank string being printed
getal:  cmp di, 9000h
        jb .b
        mov al, [di]
        inc di
        ret
.b:     push es
        mov es, [cs:bseg]
        mov al, [es:di]
        pop es
        inc di
        or al, al
        jnz .r
        mov di, [cs:back]       ; end of the bank string: go on behind the slot in the script, al = 0 ends the text
.r:     ret
getdl:  push ax
        call getal
        mov dl, al
        pop ax
        ret

newcode:
        cmp al, 0E5h
        je half
        cmp al, 0E6h
        je bankref
        cmp al, 0E7h
        je bankshort
        sub al, 0D3h            ; the original table of signs
        add al, al
        jmp near 1D49h

bankshort:
        push es
        push bx
        mov bl, [di]
        xor bh, bh
        jmp short bankgo
bankref:
        push es
        push bx
        mov bx, [di]            ; string number
bankgo:
        lea ax, [di-1]
        mov dx, BANK
        mov es, dx
        shl bx, 1
        shl bx, 1
        add ax, [es:bx+2]
        mov [cs:back], ax
        add dx, [es:bx]
        mov [cs:bseg], dx
        xor di, di
        pop bx
        pop es
        jmp near 1D10h

half:   mov al, [0C080h]        ; column in full characters
        xor ah, ah
        add ax, ax
        mov [cs:hx], ax
.next:  call getal
        cmp al, 0E5h
        je .end
        or al, al
        je .stop
        push ax
        mov al, [0C081h]        ; line
        xor ah, ah
        mov bx, 280h
        mul bx
        add ax, [cs:1CE3h]      ; window's top left corner in the picture
        add ax, [cs:hx]
        sub ax, 0C000h
        xor dx, dx
        mov bx, 50h
        div bx                  ; ax = picture line, dx = column
        add ax, 7
        shr ax, 1
        shr ax, 1
        shr ax, 1
        push dx
        mov bx, 0A0h
        mul bx
        pop bx
        add bx, bx
        add bx, ax
        pop ax
        push ds
        mov dx, 0A000h
        mov ds, dx
        xor ah, ah
        mov [bx], ax
        mov ah, [cs:14D7h]      ; colour, as the game does it
        mov cl, 3
        ror ah, cl
        or ah, 1
        mov al, ah
        xor ah, ah
        mov [bx+2000h], ax
        pop ds
        inc word [cs:hx]
        jmp .next
.stop:  mov di, [cs:back]       ; safety: an unclosed run
        xor al, al
        mov [cs:14E7h], di
        ret
.end:   mov ax, [cs:hx]
        inc ax
        shr ax, 1
        mov [0C080h], al
        jmp near 1D10h
