; ============================================================================
; Stage 8 - The molt (stage8/spec.md), ring 8a - the floor.
;
; The seed: ring 7d's source, copied at ring 8a item 1 byte for byte, with
; the loader moved out of it at item 14 into stage8/loader.asm, included at
; .text's start below - efi_main from the firmware to the handover, serial,
; paging with the image's 2 MB page split so that the whole of .text is
; read-only (CR0.WP on every core), the IDT, the disk's read path, SHA-256,
; and their constants. The loader's file is frozen at item 16b; this one is
; not. Item 15 added the molt's seed half (stage8/PARTS.md): the slot's
; services and upcalls, the raw ring, shadow's comparison, the polled loop
; with a part loaded, and the four words. Built with:  nasm -f bin stage8/stage8.asm -o stage8/out/BOOTX64.EFI
; from the repo root (stage8/mkimage.sh), which the include path assumes.
; Stage 7's text follows.
;
; Stage 7 ring 7a - The disk.
;
; Grown on Stage 6's proven body (the glass, the store of plans, the
; pointer - all kept, every serial line under S7: now): across ring 7a's
; plan items 9 and 10 the virtio-blk driver is replaced by an AHCI driver
; per stage7/DISK.md - one SATA disk, a GPT the guest writes, the notebook
; and the home image as two partitions with their frozen formats unchanged
; inside. Below this paragraph the file is the ring 6c source as copied at
; item 1, with the prefix renamed; the item 9 and 10 diffs are the ring's
; work. Stage 6's own text follows.
;
; Stage 6 ring 6a - The glass.
;
; Grown on Stage 5's proven body: the same hand-assembled PE32+ UEFI
; application, serial first, GOP, ExitBootServices with the stale-key
; retry, our own GDT and identity map, the IDT, the MADT walk, every core
; woken with INIT-SIPI-SIPI, the text console, the interrupt-driven
; keyboard, the virtio-blk disk and the notebook, the virtio-net NIC with
; ARP, IPv4 and a client-only TCP, the question per stage4/UMBILICAL.md,
; the forgiving marker parse and the grow request per stage5/GERMLINE.md -
; all kept. Across plan items 10 to 13 the machine grows a face
; (stage6/GLASS.md): the display's EDID read from the VGA device's own
; memory and its preferred mode taken; an obs page every counter is
; written into by the thing doing the work; four regions on the console's
; grid - the obs strip, the choices row, the conversation panel, the app
; panel - each a surface in RAM with dirty rows; a GLASS CORE, the first
; application processor, that alone paints the framebuffer from those
; surfaces at sixty frames a second and draws the strip from the page;
; and ABI 2 - an app is four callbacks, init, step, key and exit, with four
; services into its own panel, stepped by the main loop while the
; conversation stays alive beside it, Tab moving the keys between them,
; Esc the way out. The network is slirp's cage: restrict=on and one
; guestfwd, so the guest's whole world is the broker at 10.0.2.4:9999 -
; which rehearses every candidate in a headless boot of a copy of THIS
; image before delivering it.
;
; The hard safety rule, from the foundation: storage code touches only QEMU
; disk images until Stage 7, and never any disk holding real data. The only
; disk this code has ever seen is a raw file under a stage's out/. Plaintext
; inside the cage this ring; TLS lives in the broker.
;
; Built with:  nasm -f bin stage7/stage7.asm -o stage7/out/BOOTX64.EFI
;              (run from the repo root - the font incbin path is repo-relative)
;
; NASM -f bin is literal - no sections, no relocation, no linker to fix
; anything up. Because FileAlignment and SectionAlignment are both 0x1000, a
; file offset IS its RVA, so the flat output NASM produces is already the image
; the loader expects.
;
; Relocations are stripped and every memory reference is RIP-relative
; ("default rel" below), so the code does not care where it is loaded.
; ============================================================================

bits 64
default rel
org 0                           ; file offsets == RVAs

%define IMAGE_BASE      0x0000000000400000

; COM1, the same port and the same 115200 8N1 setup as Stage 0's boot sector.
; OVMF has already been using this port for its own console; we take it over.
%define COM1            0x3F8
%define COM1_IER        COM1 + 1
%define COM1_FCR        COM1 + 2
%define COM1_LCR        COM1 + 3
%define COM1_MCR        COM1 + 4
%define COM1_LSR        COM1 + 5

; Where the application processors start life. A 4 KB-aligned page below 1 MB,
; because a processor coming out of INIT-SIPI-SIPI begins in real mode at
; CS = vector<<8, IP = 0. Claimed from the firmware before boot services go.
%define TRAMP_BASE      0x8000

; The memory map buffer is static, in our own BSS, rather than pool-allocated.
; Allocating changes the very map whose key we are about to hand to
; ExitBootServices, so a static buffer sidesteps the whole dance.
%define MAP_BUF_SIZE    0x4000
%define BSP_STACK_SIZE  0x4000

; Every byte sent to serial is also teed into this mirror buffer, so the
; console (plan item 9) can replay the boot log exactly as the wire carried
; it. 8 KB holds the nine boot lines many times over; once full, the mirror
; quietly stops growing rather than wrapping - the boot log is what matters.
%define LOG_BUF_SIZE    0x2000

; The console's text shadow: one byte per cell. 64 KB holds 128x128 cells -
; this machine's 2048x2048 mode exactly - with room over for larger modes; a
; mode needing more is a reported error, not an overrun.
%define SHADOW_SIZE     0x10000

; The scancode ring between the keyboard interrupt and the main loop. A power
; of two, so head and tail wrap with a mask. 256 bytes is dozens of
; keystrokes of headroom; a full ring drops bytes rather than overwriting.
%define KBD_RING_SIZE   0x100

; The mouse ring (ring 6c, GLASS.md "The device"): one entry per complete
; packet - the stamp, the cell word, the buttons held, the buttons newly
; pressed - the keyboard ring's discipline. 64 entries, dropped when full.
%define MSE_RING_SIZE   64
%define MSE_ENTRY       16
%define ME_STAMP        0               ; u64  the TSC at the packet's first byte
%define ME_CELL         8               ; u32  row << 16 | col
%define ME_BUTTONS      12              ; u8   bits 0-2 held after the packet
%define ME_PRESSED      13              ; u8   bits newly set by the packet
%define I8042_WAIT_TRIES 100            ; x 10 ms: the bound on one controller or mouse answer
                                        ; (ring 7c: a second - a PS/2 mouse's self-test after
                                        ; a reset is specified at up to 500 ms; the twin
                                        ; answers on the first poll)

; The choices row's click targets (ring 6c, GLASS.md "The click on the
; choices row"): rebuilt by choices_update with the row, one entry per item -
; its first and last column, what a press does (a key, or the launch of a
; home entry) and the argument.
%define HIT_MAX         5
%define HIT_ENTRY       8
%define HT_FIRST        0               ; u16
%define HT_LAST         2               ; u16
%define HT_KIND         4               ; u8: HIT_KEY or HIT_LAUNCH
%define HT_ARG          5               ; u8: the key byte, or the home entry's index
%define HIT_KEY         1
%define HIT_LAUNCH      2

; Spare 4 KB page-table pages for map_mmio_2m: a BAR above the identity map
; needs a new PDPT and a new PD (and, above 512 GB, a new PML4 entry pointing
; at them). Two pages per region beyond the map; eight is room for four such
; regions, and exhaustion is a reported error, not an overrun.
%define SPARE_PAGES     8

; The virtqueue (see "The disk" below): our static ring capacity, the
; descriptor and ring flags, the virtio-blk request types, and the bound on
; the completion poll.
%define VQ_MAX              256
%define VQ_DESC_NEXT        1
%define VQ_DESC_WRITE       2
%define VQ_AVAIL_NO_INT     1
%define VBLK_T_IN           0           ; a read
%define VBLK_T_OUT          1           ; a write
%define VBLK_S_OK           0
%define VQ_POLL_TRIES       25000       ; x 200 us = about five seconds

; The virtio DEVICE BLOCK (plan decision 9): one per device in BSS, addressed
; through RBP by every virtio routine. The four capability addresses are
; consecutive and indexed by cfg_type (1-4) in vio_attach, so their order is
; load-bearing. Queue blocks follow, one per virtqueue.
%define VIO_BDF             0           ; u32  bus<<16 | device<<11 | function<<8
%define VIO_FOUND           4           ; u32  non-zero once the scan placed a BDF here
%define VIO_COMMON          8           ; u64  common configuration, linear address
%define VIO_NOTIFY          16          ; u64  notification region base
%define VIO_ISR             24          ; u64  ISR status (never read - we poll)
%define VIO_DEVICE          32          ; u64  device-specific configuration
%define VIO_NMULT           40          ; u32  notify_off_multiplier
%define VIO_Q               48          ; the queue blocks start here
%define VQ_BLK              48          ; bytes per queue block
%define Q_SIZE              0           ; u32  the queue's size, from the device
%define Q_MASK              4           ; u32  size - 1
%define Q_LAST_USED         8           ; u32  the next used index we expect
%define Q_DOORBELL          16          ; u64  where a 16-bit write of the queue number notifies
%define Q_DESC              24          ; u64  descriptor table
%define Q_AVAIL             32          ; u64  available ring
%define Q_USED              40          ; u64  used ring
%define VIO_QUEUES          2           ; queue blocks per device block
%define VIO_SECTORS         (VIO_Q + VIO_QUEUES * VQ_BLK)  ; u32 a disk's capacity (ring 6b)
%define VIO_BLOCK_SIZE      (VIO_SECTORS + 8)

; The AHCI controller (stage7/DISK.md, ring 7a): the HBA's registers, a
; port's registers, the command header and table this driver builds, and
; the two partition descriptors over the chosen port.
%define AHCI_CLASS          0x010601    ; class 01, subclass 06, interface 01: bits 31:8 of register 8
%define HBA_CAP             0x00
%define HBA_GHC             0x04
%define HBA_PI              0x0C
%define HBA_PORTS           0x100       ; port 0's registers; 0x80 bytes per port
%define GHC_AE              (1 << 31)
%define GHC_IE              (1 << 1)
%define PX_CLB              0x00
%define PX_CLBU             0x04
%define PX_FB               0x08
%define PX_FBU              0x0C
%define PX_IS               0x10
%define PX_IE               0x14
%define PX_CMD              0x18
%define PX_TFD              0x20
%define PX_SIG              0x24
%define PX_SSTS             0x28
%define PX_SERR             0x30
%define PX_CI               0x38
%define PXCMD_ST            (1 << 0)
%define PXCMD_SUD           (1 << 1)    ; spin-up device (ring 7c)
%define PXCMD_FRE           (1 << 4)
%define PXCMD_FR            (1 << 14)
%define PXCMD_CR            (1 << 15)
%define PXIS_TFES           (1 << 30)
%define TFD_ERR             (1 << 0)
%define TFD_DRQ             (1 << 3)
%define TFD_BSY             (1 << 7)
%define SIG_SATA_DISK       0x00000101
%define FIS_H2D             0x27
%define ATA_IDENTIFY        0xEC
%define ATA_READ_DMA_EXT    0x25
%define ATA_WRITE_DMA_EXT   0x35
%define CT_PRDT             0x80        ; the one PRD, after the 64-byte FIS and the 16-byte ACMD
%define AHCI_STOP_TRIES     2500        ; x 200 us = half a second
%define AHCI_PROBE_TRIES    5000        ; x 200 us = one second for a port's Phy to come up
%define AHCI_SPINUP_TRIES   50000       ; x 200 us = ten seconds for a disk spinning up from rest (ring 7c, AHCI 1.3 10.1.2)
%define CAP_SSS             (1 << 27)   ; staggered spin-up supported: a port's device is not detected until PxCMD.SUD
%define MAX_PORTS           32
%define PART_BASE           0           ; u32  the partition's first LBA
%define PART_SECTORS        4           ; u32  its length in sectors
%define DISK_GERMOS         0           ; DISK.md's five words
%define DISK_BLANK          1
%define DISK_GPT            2
%define DISK_TORN           3
%define DISK_OTHER          4
%define DISK_DAMAGED        5           ; W7 (c), ring 8d item 15's draft
%define GPT_FIRST_USABLE    34
%define GPT_ENTRIES         128
%define GPT_ENTRY           128
%define GPT_ENTRY_SECTORS   32
%define GPT_MIN_SECTORS     67617       ; DISK.md: the smallest disk the two partitions fit
%define GPT_NOTES_FIRST     2048        ; DISK.md: the partitions the writer makes
%define GPT_HOME_FIRST      34816

; The NIC's receive buffers (plan decision 8): sixteen of 2048 bytes, each
; holding the 12-byte virtio-net header and a whole frame, since buffers do
; not merge. One transmit buffer of the same size.
%define NIC_RX_BUFS         16
%define NIC_RX_BUF          2048
%define VNET_HDR_LEN        12          ; struct virtio_net_hdr with num_buffers

; The e1000e (stage7/WIRE.md, ring 7b): the NIC the metal has, beside the
; virtio-net driver above. Found by vendor, class and a table of three
; device ids; BAR0 is the 128 KB register set, mapped uncached. Legacy
; descriptors, sixteen bytes each: the receive ring over the virtio
; driver's sixteen buffers (offset by its twelve-byte header, so the
; frame arithmetic is shared), the transmit ring over the one transmit
; buffer. Polled, interrupts masked, every wait bounded.
%define PCI_VENDOR_INTEL    0x8086
%define E1K_CLASS           0x020000    ; class 02, subclass 00, interface 00: bits 31:8 of register 8
%define E1K_ID_COUNT        3           ; the ids in e1k_ids: 82574L (the twin), 82579LM (the HP), 82579V
%define E1K_BAR_SIZE        0x20000     ; 128 KB, the register set
%define E1K_CTRL            0x0000
%define E1K_STATUS          0x0008
%define E1K_ICR             0x00C0
%define E1K_IMC             0x00D8
%define E1K_RCTL            0x0100
%define E1K_TCTL            0x0400
%define E1K_TIPG            0x0410
%define E1K_RDBAL           0x2800
%define E1K_RDBAH           0x2804
%define E1K_RDLEN           0x2808
%define E1K_RDH             0x2810
%define E1K_RDT             0x2818
%define E1K_TDBAL           0x3800
%define E1K_TDBAH           0x3804
%define E1K_TDLEN           0x3808
%define E1K_TDH             0x3810
%define E1K_TDT             0x3818
%define E1K_RFCTL           0x5008
%define E1K_MTA             0x5200      ; 128 dwords
%define E1K_RAL0            0x5400
%define E1K_RAH0            0x5404
%define E1K_MRQC            0x5818
; Read by e1k_tx_state, the diagnostic on the transmit timeout path (ring
; 7c item 17): the registers that say what the PCH's LAN did with a
; descriptor the twin's 82574L always completes. Written by the hardware
; bits step of e1k_attach (item 18), from the HP's fourth watched boot.
%define E1K_CTRL_EXT        0x0018
%define E1K_TXDCTL0         0x3828
%define E1K_TXDCTL1         0x3928
%define E1K_TARC0           0x3840
%define E1K_TARC1           0x3940
%define E1K_FWSM            0x5B54      ; firmware semaphore: does the ME hold the interface
; The registers the monitor's d command reads beside the e1k: line (ring
; 7c item 20): the ones Linux's ich8lan reset and init touch that this
; driver does not, and the receive ring's own.
%define E1K_PBA             0x1000
%define E1K_WUC             0x5800
%define E1K_WUFC            0x5808
%define E1K_MANC            0x5820
%define E1K_FCRTL           0x2160
%define E1K_FCRTH           0x2168
%define E1K_FCTTV           0x0170
%define E1K_KABGTXD         0x3004
%define E1K_FEXTNVM3        0x003C
%define E1K_EXTCNF_CTRL     0x0F00
%define E1K_RXDCTL          0x2828
%define E1K_GCR             0x5B00
%define MON_LINE_MAX        64          ; the monitor's line buffer, NUL included
; The ME's window (ring 7c item 19), from the HP's fifth watched boot: with
; FWSM.FW_VALID (bit 15) set the 82579's Management Engine shares the MAC's
; registers, and a host write issued while FWSM.PCIM2PCI (bit 24, "ME
; PCIm-to-PCI active") is set can be lost. Linux's __ew32_prepare spins on
; that bit before every register write under FLAG2_PCIM2PCI_ARBITER_WA
; (ich8lan.c: "Enable workaround for 82579 w/ ME enabled"), at most
; E1000_ICH_FWSM_PCIM2PCI_COUNT (2000) waits of 50 us; e1k_write does the
; same on every e1000e, and e1k_verify reads a ring register back.
%define FWSM_PCIM2PCI       (1 << 24)   ; ich8lan.h E1000_ICH_FWSM_PCIM2PCI
%define E1K_PCIM2PCI_TRIES  2000        ; x 50 us = 100 ms, Linux's bound
%define E1K_HOLD_TRIES      8           ; rewrites of a ring register before the named error
; The hardware bits Linux's e1000_initialize_hw_bits_ich8lan sets on every
; init of the PCH's LAN before it transmits (ich8lan.c), split as Linux
; splits them between the 82574L and the 82579LM:
;   CTRL_EXT bit 22 - a defined bit on the 82574 ("Tx LS Flow"), set on both.
;   TXDCTL bit 22 - reserved in the 82574 datasheet, yet Linux sets it on
;     the 82574 too (e1000_initialize_hw_bits_82571), so set on both queues
;     of both parts.
;   TARC0 bit 26 - reserved in the 82574 datasheet, yet Linux sets it on the
;     82574 too; set on both.
;   TARC0 bits 23, 24, 27 and TARC1 bits 24, 26, 30 - reserved on the 82574
;     and never written there by Linux (it clears TARC0 27); the PCH parts
;     only (e1k_idx non-zero: 0x1502, 0x1503).
;   TARC1 bit 28 - Linux sets it when TCTL.MULR (bit 28) is clear and
;     clears it when MULR is set. From item 21 TCTL always carries MULR, so
;     the bit is cleared; the PCH parts only. The HP's monitor session, 18
;     September 2026, proved this pair: TCTL 0x3003f0fa, TARC1 0x45000403.
%define CTRL_EXT_TXLS_FLOW  (1 << 22)
%define TXDCTL_BIT22        (1 << 22)
%define TARC0_COMMON        (1 << 26)
%define TARC0_PCH           ((1 << 23) | (1 << 24) | (1 << 27))
%define TARC1_PCH           ((1 << 24) | (1 << 26) | (1 << 30))
%define TARC1_MULR_CLEAR    (1 << 28)   ; cleared while TCTL.MULR is set (item 21)
%define CTRL_SLU            (1 << 6)
%define CTRL_ILOS           (1 << 7)
%define CTRL_FRCSPD         (1 << 11)
%define CTRL_FRCDPX         (1 << 12)
%define CTRL_RST            (1 << 26)
%define CTRL_PHY_RST        (1 << 31)
%define CTRL_LINK_KEEP      ((~(CTRL_FRCSPD | CTRL_FRCDPX | CTRL_ILOS | CTRL_PHY_RST)) & 0xFFFFFFFF)
%define STATUS_LU           (1 << 1)
%define RAH_AV              (1 << 31)
%define RCTL_EN             (1 << 1)
%define RCTL_BAM            (1 << 15)
%define RCTL_SECRC          (1 << 26)   ; BSIZE 00 and BSEX 0: 2048-byte buffers; LPE clear
%define RFCTL_EXSTEN        (1 << 15)
%define TCTL_EN             (1 << 1)
%define TCTL_PSP            (1 << 3)
%define TCTL_CT             (0x0F << 4)
%define TCTL_COLD           (0x3F << 12)
%define TCTL_CT_FIELD       (0xFF << 4)     ; bits 4 to 11, the collision threshold
%define TCTL_COLD_FIELD     (0x3FF << 12)   ; bits 12 to 21, the collision distance
%define TCTL_MULR           (1 << 28)   ; multiple request support: the 82579LM's reset default carries it
%define E1K_TIPG_COPPER     0x00602008  ; IPGT 8, IPGR1 8, IPGR2 6 - the reset default, written anyway
%define E1K_DESC            16
%define E1K_RX_DESCS        16          ; NIC_RX_BUFS
%define E1K_TX_DESCS        8           ; the smallest ring, 128 bytes
%define RXD_LEN             8           ; u16
%define RXD_STATUS          12          ; u8: DD bit 0, EOP bit 1
%define RXD_ERRORS          13          ; u8: non-zero, the frame is recycled unread (A4)
%define RXD_DD              1
%define RXD_EOP             2
%define TXD_LEN             8           ; u16
%define TXD_CMD             11          ; u8: EOP, IFCS, RS
%define TXD_STA             12          ; u8: DD bit 0
%define TXD_EOP             1
%define TXD_IFCS            2
%define TXD_RS              8
%define TXD_DD              1
%define E1K_RESET_TRIES     5000        ; x 200 us = one second
%define E1K_LINK_TRIES      50000       ; x 200 us = ten seconds (measured at item 1)
%define NIC_VIRTIO          1           ; nic_kind: which driver owns net_send and net_poll
%define NIC_E1000E          2

; The notebook (stage3/NOTEBOOK.md): one note per 512-byte sector, the text
; from offset 12, so a note is at most 500 bytes. The line buffer is capped
; there: what is on screen is exactly what will be on disk.
%define NOTE_MAX            500
%define NB_TEXT_OFF         12
; Ring 9b (stage9/HANDS.md 6.2): a line the hands typed is journaled after the
; 13 bytes "hands: typed ", so it holds at most NOTE_MAX - 13 = 487 bytes.
%define HANDS_TYPED_LEN     13
%define HANDS_MAX           (NOTE_MAX - HANDS_TYPED_LEN)

; The home image (stage6/HOME.md, ring 6b): the home partition, from Stage
; 7 (DISK.md). Sector 0 the header, sectors 1-8 the table of sixteen
; 256-byte entries, the builds from sector 9 - every sector relative to
; the partition. The table lives in RAM from boot.
%define HOME_TABLE_FIRST    1
%define HOME_TABLE_SECTORS  8
%define HOME_DATA_FIRST     9
%define HOME_ENTRY          256
%define HOME_ENTRIES        16
%define HE_NAME             0x00        ; 32 bytes, NUL-padded
%define HE_CUR              0x20        ; the current build: size, first, sectors, zero, sha256
%define HE_PREV             0x50        ; the previous build, the same shape
%define HE_CHOICES          0x80        ; the frame's four 13-byte choice slots
%define HE_PAD              0xB4        ; zero to the end of the entry
%define HB_SIZE             0           ; a build's fields, from its start
%define HB_FIRST            4
%define HB_SECTORS          8
%define HB_ZERO             12
%define HB_SHA              16
%define HB_BYTES            0x30

; The component region (stage5/GERMLINE.md, "The component region, and line
; twelve"): 0x100040 bytes of our own BSS, page-aligned. A grow response is
; received straight into it from +28, so the 4-byte length prefix sits at
; +28..+31, the kind byte and header at +32..+63, and the blob - byte 32 of
; the frame's content - at +64, 64-aligned; the largest legal frame (4 + 32
; + 1 MB) ends exactly at +0x100040. Measured before planning: a blob
; copied here and called returns - our page tables carry no NX bits.
; Ring 6a (GLASS.md, "The wire"): the region grows to 0x100080 so that an
; app frame - a 96-byte header, the blob at byte 100 of the frame - received
; at +28 puts the blob at +128, 64-aligned, and the largest legal frame
; (4 + 96 + 1 MB) ends exactly at +0x100080. Line thirteen prints +128.
%define COMP_REGION_SIZE    0x100080
%define COMP_RX_OFF         28          ; where the response stream begins
%define COMP_BLOB_OFF       64          ; a Stage 5 component's first byte (kind 0x01; retired at item 13)
%define COMP_HDR            32          ; a Stage 5 component's header (retired at item 13)
%define APP_HDR             96          ; an app frame's kind byte and the 95 after it
%define APP_BLOB_OFF        128         ; where an app's first byte lives
%define COMP_BLOB_MAX       0x100000    ; the cap, 1048576 bytes
%define COMP_RX_MAX         (4 + APP_HDR + COMP_BLOB_MAX)

; The display's EDID (GLASS.md, "The screen"): 128 bytes read from the VGA
; device's BAR2, the preferred mode from the first detailed timing
; descriptor at byte 54.
%define EDID_QEMU_VGA       0x11111234  ; device 0x1111 : vendor 0x1234 - the one display whose BAR2 is an EDID
%define EDID_BYTES          128
%define EDID_DTD1           54

; The obs page (GLASS.md, "The obs page"): one page of u64 fields, each
; written by the thing doing the work and read by the glass core, the twin
; and the harness (through the monitor's xp). Line fourteen says where.
%define OBS_MAGIC           0x00
%define OBS_TSC_PER_MS      0x08
%define OBS_TSC_BOOT        0x10
%define OBS_MODE            0x18
%define OBS_GLASS_APIC      0x20
%define OBS_FRAMES          0x28
%define OBS_FRAME_LAST      0x30
%define OBS_FRAME_WORST     0x38
%define OBS_PHOTON_LAST     0x40
%define OBS_PHOTON_WORST    0x48
%define OBS_KEYS            0x50
%define OBS_KEYS_HW         0x58
%define OBS_ERRORS          0x60
%define OBS_QUESTIONS       0x68
%define OBS_REQUESTS        0x70
%define OBS_NOTES           0x78
%define OBS_DISK_REQS       0x80
%define OBS_DISK_WAIT       0x88
%define OBS_WIRE_CONNS      0x90
%define OBS_BYTES_IN        0x98
%define OBS_BYTES_OUT       0xA0
%define OBS_WIRE_WAIT       0xA8
%define OBS_GROWS_GEN       0xB0
%define OBS_GROWS_SERVED    0xB8
%define OBS_STEPS           0xC0
%define OBS_STEP_LAST       0xC8
%define OBS_STEP_WORST      0xD0
%define OBS_TT_LAST         0xD8
%define OBS_TT_WORST        0xE0
%define OBS_FOCUS           0xE8
%define OBS_COLS            0xF0
%define OBS_ROWS            0xF8
%define OBS_NAME            0x100
%define OBS_ECHO_STAMP      0x120
%define OBS_ECHO_PENDING    0x128
%define OBS_NOW             0x130
%define OBS_SURF_STRIP      0x140
%define OBS_SURF_CHOICES    0x180
%define OBS_SURF_CONV       0x1C0
%define OBS_SURF_APP        0x200
; Ring 6c (GLASS.md, "The obs page, from 0x240"): the pointer's fields.
%define OBS_PTR_X           0x240
%define OBS_PTR_Y           0x248
%define OBS_PTR_CELL        0x250
%define OBS_PACKETS         0x258
%define OBS_BUTTONS         0x260
%define OBS_MOUSE_HW        0x268
%define OBS_PTR_STAMP       0x270
%define OBS_PTR_PENDING     0x278
%define OBS_POINTER_LAST    0x280
%define OBS_POINTER_WORST   0x288
%define OBS_CLICKS          0x290
%define OBS_HITS            0x298
%define OBS_MOUSE_BYTES     0x2A0
%define OBS_RESYNCS         0x2A8
%define OBS_MOUSE_ID        0x2B0
%define OBS_I8042_CMD       0x2B8
%define OBS_AHCI_CAP        0x2C0       ; DISK.md: the HBA's CAP, PI, the chosen port
%define OBS_AHCI_PI         0x2C8
%define OBS_AHCI_PORT       0x2D0
; Ring 7d (stage7/TRIALS.md, "The obs page, from 0x2E0"): the trial's sixteen
; words, one writer each; the page is zero from 0x360.
%define OBS_TRIAL_SITTING   0x2E0
%define OBS_TRIAL_BLOCK     0x2E8
%define OBS_TRIAL_LAYOUT    0x2F0
%define OBS_TRIAL_CUE       0x2F8
%define OBS_TRIAL_TARGET    0x300
%define OBS_CUE_STAMP       0x308
%define OBS_CUE_PENDING     0x310
%define OBS_TRIAL_HITS      0x318
%define OBS_TRIAL_MISSES    0x320
%define OBS_HIT_LAST        0x328
%define OBS_HIT_WORST       0x330
%define OBS_LAYOUT_DEFAULT  0x338
; Ring 8t (trials/TRIALS2.md, "The obs page"): one word of trial one's four
; reserved words - 2 from a trial-two sitting's start to the boot's end.
%define OBS_TRIAL_NUMBER    0x340
%define T2_CUES             20          ; TRIALS2.md, "The design": twenty cues a block
%define T2_WARMUP           10          ; block 0, the warm-up
%define T2_REST_MS          5000
%define TS_QUESTION         4           ; ring 8t: the preference asked, the sitting done
%define TRIAL_CUES          10          ; TRIALS.md, "The design"
%define TRIAL_BLOCKS        8
%define TRIAL_PAUSE_MS      500
%define TRIAL_REST_MS       2000
%define TS_NONE             0           ; trial_state: no cue
%define TS_CUE              1           ; a cue is showing (or about to be painted)
%define TS_PAUSE            2           ; the 500 ms after a hit
%define TS_REST             3           ; the 2000 ms between blocks
%define BLK_MED             0           ; a block record: u32 median, u8 misses, u8 layout
%define BLK_MISSES          4
%define BLK_LAYOUT          5
%define BLK_ENTRY           8
%define SURF_CELLS          0
%define SURF_DIRTY          8
%define SURF_ROW0           16
%define SURF_COL0           24
%define SURF_ROWS           32
%define SURF_COLS           40
%define SURF_CURSOR         48
%define MODE_PROMPT         0
%define MODE_ASKING         1
%define MODE_GROWING        2
%define MODE_RUNNING        3
%define MODE_INSTALLING     4           ; ring 6b: a request that begins "install"
%define MODE_TRIAL          5           ; ring 7d: a sitting in progress (TRIALS.md)

; The surfaces (GLASS.md, "Surfaces and the glass core"): cell buffers and
; a dirty byte per row. Capacities are for any mode we can run; the sizes
; used are measured from the mode at boot.
%define SURF_ROWS_MAX       256
%define STRIP_CELLS         0x400       ; 2 rows of up to 512 columns
%define PANEL_CELLS         0x10000     ; the conversation's SHADOW_SIZE, and the app's
%define STRIP_LEN           87          ; each strip row's text
%define CELL_BLOCK          0x01        ; a solid foreground block
%define FRAME_HZ            60

; ABI 2 (GLASS.md, "An app is four callbacks", "The wire"): the frame's
; header fields, the blob's offset table, the step pacing.
%define APP_KIND            2
%define APP_ABI             2
%define APPH_ABI            1           ; header offsets, from the kind byte
%define APPH_SOURCE         2
%define APPH_LEN            4
%define APPH_NAME           8
%define APPH_INSTALLED      40
%define APPH_CHOICES        44
%define APP_NAME_MAX        32
%define APP_CHOICES         4
%define APP_CHOICE_BYTES    13
%define APP_LABEL_MAX       12
%define APP_CHOICES_SHOWN   3
%define BLOB_HDR            16          ; four u32 offsets: init, step, key, exit
%define CB_INIT             0
%define CB_STEP             4
%define CB_KEY              8
%define CB_EXIT             12
%define CB_POINT            24          ; ring 6c: the fifth offset, after the magic
%define POINT_HDR           28          ; the five-callback header's length
%define POINT_MAGIC_OFF     16          ; the eight bytes POINTER2
%define STEP_GAP_MS         10
%define FOCUS_PROMPT        0
%define FOCUS_APP           1

; The strip's field offsets, computed from GLASS.md's format strings.
%define STRIP0_UP     3
%define STRIP0_CORE   15
%define STRIP0_FR     21
%define STRIP0_FL     28
%define STRIP0_FW     33
%define STRIP0_PL     41
%define STRIP0_PW     46
%define STRIP0_K      53
%define STRIP0_HW     61
%define STRIP0_ERR    69
%define STRIP0_SL     78
%define STRIP0_SW     83
%define STRIP1_MODE   0
%define STRIP1_Q      21
%define STRIP1_N      27
%define STRIP1_GG     33
%define STRIP1_GS     37
%define STRIP1_DR     46
%define STRIP1_DW     51
%define STRIP1_WC     60
%define STRIP1_WW     64
%define STRIP1_IN     74
%define STRIP1_OUT    81
; Ring 6c: the strip's third field, row 0 from column 88, only once the
; mouse has spoken (GLASS.md, "Pointer input-to-photon, and the strip's
; third field"). Column 87 stays blank.
%define STRIP0_PT     91                ; pt LL.L
%define STRIP0_PTW    96                ; /WW.W
%define STRIP0_PK     104               ; pk NNNN
%define STRIP0_CL     112               ; cl NNN
%define STRIP_PT_LEN  28                ; " pt 00.0/00.0 pk 0000 cl 000"

; More enabled processors than this in the MADT is an error we report, not a
; buffer we overrun. mlrig has 32 logical CPUs; the mirror run uses all of them.
%define MAX_CORES       64
%define AP_STACK_SIZE   0x2000

; Fixed offsets of the patch area inside the trampoline page. The BSP fills
; these in before waking anyone, so the application processors never write to
; the page and there is no race in it.
%define TR_GDTR32       0x100           ; limit16 + base32, for a real-mode lgdt
%define TR_CR3          0x108
%define TR_FPTR_PM32    0x110           ; offset32 + selector16
%define TR_FPTR_LONG    0x118           ; offset32 + selector16
%define TR_PAGE_USED    0x200           ; how much of the page we copy

; PIT channel 2 counts at 1.193182 MHz. Boot services' Stall() is gone by the
; time we need these, so the delays INIT-SIPI-SIPI requires are our own.
%define PIT_10MS        11932
%define PIT_200US       239
%define PIT_50US        60              ; 50.3 us: Linux's udelay(50) between FWSM polls (item 19)
%define PIT_25MS        29830

; PCI command register bits (the loader's AHCI and the seed's NICs; above
; the loader's include, since NASM's %define is positional).
%define PCI_CMD_MEMORY      (1 << 1)
%define PCI_CMD_MASTER      (1 << 2)    ; no DMA without it
%define PCI_CMD_INTX_OFF    (1 << 10)   ; we poll; the PIC has only IRQ1 open

%define EFI_INVALID_PARAMETER   0x8000000000000002
%define EFI_BUFFER_TOO_SMALL    0x8000000000000005
%define SECT_ALIGN      0x1000
%define FILE_ALIGN      0x1000

; ---------------------------------------------------------------------------
; The molt (stage8/PARTS.md), ring 8a - its constants, above the loader's
; include (NASM's %define is positional).
; ---------------------------------------------------------------------------
%macro SAVE_ALL 0
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    rbp
        push    r8
        push    r9
        push    r10
        push    r11
        push    r12
        push    r13
        push    r14
        push    r15
%endmacro
%macro RESTORE_ALL 0
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     r11
        pop     r10
        pop     r9
        pop     r8
        pop     rbp
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
%endmacro

%define SLOT_N          2               ; ring 8d: the slot table, i8042 then disk
%define SLOT_I8042      0
%define SLOT_DISK       1

; Ring 8d (PARTS.md, "Ring 8d: the disk"): the disk slot's gate, turns and checks. The names keep
; out of the prefixes bench-disk.py copies from this file for the old driver (PX_, AHCI_, OBS_DISK_ ...).
%define PH_XFER         24              ; the disk slot's offset 24: xfer(op, lba, buf, svc)
%define GATE_FLUSH      2               ; disk_gate's third operation, beside VBLK_T_IN and VBLK_T_OUT
%define PXSCTL_REG      0x2C            ; PxSCTL: DET in bits 3:0, the COMRESET
%define PXSACT_REG      0x34            ; PxSACT: NCQ commands still queued (item 17's second review)
%define PXSERR_ERRS     0x0F00          ; PxSERR bits 11 to 8: the pet's condition 5 for the disk
%define WHY_READBACK    3               ; the disk's own demotion reasons (W1)
%define WHY_FAILED      4
%define WHY_DISAGREE    5
%define F_READ          1               ; a finding's <what>
%define F_WROTE         2
%define F_FAILED        3
%define F_SLOW          4
%define OBS_8D_FLUSH_OLD 0x368          ; the obs page's ring 8d words
%define OBS_8D_FLUSH_PART 0x370
%define OBS_8D_OUTSIDE  0x378
%define OBS_8D_NESTED   0x380
%define OBS_8D_SERR     0x388
%define SWEEP_FIRST     2048            ; both partitions, LBA 2,048 to 67,583
%define SWEEP_CHUNKS    1024
%define SWEEP_CHUNK     64
%define SLOW_FROM       7               ; the 8th chunk, counted from 0
%define FP_MAX          32768           ; the notebook's sectors that can hold a fingerprint
%define HOME_FP         9               ; the home's header and table
%define FP_STEP         64              ; a shadow boot's fingerprint check: sectors a main loop turn
%define SERIAL_CAP_DISK 8               ; serial_line, the disk's table: lines a boot
%define TCO_HOLD_MS     45000           ; germos tco hold
%define RESET_TRIES     5000            ; x 200 us: a second for DET 3 after a COMRESET
%define BUSY_TRIES      25000           ; x 200 us: five seconds for BSY to clear after it
%define GHCR_HR         1               ; GHC.HR, bit 0: an HBA reset in progress (item 17's third review, G)
%define HR_TRIES        5000            ; x 200 us: a second for GHC.HR to clear (AHCI 1.3.1 10.4.3)
%define SALP_CAP        (1 << 26)       ; CAP.SALP: PxCMD.ALPE and ASP are writable (item 17's sixth run)
%define LPM_BITS        0x0C000000      ; PxCMD.ALPE (bit 26) and ASP (bit 27), kept at the handover
%define LPM_ICC         0xF0000000      ; PxCMD.ICC, bits 31:28: written 0, no transition asked

; A part ("A part")
%define PART_MAX        65536
%define PART_HDR        96
%define PH_ABI          4
%define PH_SLOT         8
%define PH_BODY         16
%define PH_INIT         20
%define PH_BYTE         24
%define PH_HEALTH       28
%define PH_NAME         32
%define PH_SHA          48
%define PART_ABI        3

; The part frame ("The request and the part frame"): at +28 of the
; component region the length prefix, the 32-byte header at +32, the part
; at +64.
%define PF_KIND         0x03
%define PF_HDR          32
%define PF_PART_OFF     64
%define PFH_ABI         1
%define PFH_SOURCE      2
%define PFH_LEN         4
%define PFH_BOOTS       8
%define PFH_KEYS        12
%define PFH_PACKETS     16

; A slot's state
%define ST_GENERIC      0
%define ST_SHADOW       1
%define ST_LIVE         2
%define ST_DEMOTED      3
%define WHY_WATCHDOG    1
%define WHY_UNHEALTHY   2

; The scan's per-slot record
%define ACC_MAX         4
%define BLD_MAX         8
%define AC_BUILD        0               ; 16 hex
%define AC_BOOTS        16
%define AC_KEYS         20
%define AC_PK           24
%define AC_D            28
%define AC_PKEYS        32              ; the pending boot's last count note
%define AC_PPK          36
%define AC_PD           40
%define AC_SBOOT        44              ; the last shadow boot's number
%define AC_LBOOT        48              ; the last live boot's number
%define AC_HBOOT        52              ; the live boot whose healthy note counted
%define AC_PROB         56
%define ACC_SIZE        64
%define BD_BUILD        0
%define BD_THR          16              ; boots, keys, packets
%define BD_BKIND        28              ; the state before its last install
%define BD_BWHY         29
%define BD_BBUILD       32
%define BLD_SIZE        48
%define SS_KIND         0
%define SS_WHY          1
%define SS_START        2
%define SS_NACC         3
%define SS_NBLD         4               ; u32, round robin
%define SS_BUILD        8
%define SS_ACC          24
%define SS_BLD          (SS_ACC + ACC_MAX * ACC_SIZE)
%define SS_SIZE         (SS_BLD + BLD_MAX * BLD_SIZE)

; The obs page's one ring 8a word (the sixth sentence PARTS.md supersedes)
%define OBS_MOLT_OVF    0x360

; The raw ring ("Never in interrupt context"): 256 entries, all usable -
; its head and tail run free, and an index is their low byte
%define RAW_N           256
%define RAW_ENTRY       16
%define RW_STATUS       0
%define RW_DATA         1
%define RW_FLAGS        2               ; bit 0: the byte completed a generic packet
%define RW_SEQ          4
%define RW_STAMP        8

; The comparison's queues, 256 entries of 16 bytes: u8 key or dx, i8 dy,
; u8 buttons, u8 kind, u32 tag (the raw sequence number that completed it),
; u32 its position
%define EQ_N            256
%define EQ_KEY          0
%define EQ_DY           1
%define EQ_B            2
%define EQ_KIND         3               ; 0 a key, 1 a packet
%define EQ_TAG          4
%define EQ_K            8               ; its position this boot
%define EQ_ENTRY        16
%define LKQ_N           64              ; the live key queue: u8 key, u64 stamp

%define LPC_BDF         (31 << 11)      ; 00:1f.0, the i8042 slot's identity
%define DISAGREE_NOTES  16
%define PROBATION       3
%define DMA_POOL_PAGES  16
%define PIT_1MS         1193

; The watchdog (PARTS.md, "The watchdog"): the PCH's TCO, its registers
; from TCOBASE = PMBASE + 0x60, and the loader's times
%define TCO_RLD         0x00            ; from TCOBASE: any write reloads
%define TCO1_STS        0x04            ; bit 3 TIMEOUT
%define TCO2_STS        0x06            ; bit 1 SECOND_TO_STS, bit 2 BOOT_STS
%define TCO1_CNT        0x08            ; bit 8 NMI_NOW (write 1 to clear), bit 11 TCO_TMR_HLT
%define TCO_TMR_REG     0x12
%define SMI_EN          0x30            ; from PMBASE: bit 13 TCO_EN
%define GCS_OFF         0x3410          ; from RCBA: bit 5 NO_REBOOT
%define TCO_TMR_VALUE   25              ; 30 s: 2 x 25 x 0.6 s, the datasheet's rule
%define PET_MS          1000            ; at most one reload a second
%define HEALTH_MS       60000           ; the health mark after the ready line
%define ESC_W_MS        3000            ; W, the owner's window

; ---------------------------------------------------------------------------
; DOS header. Only two fields matter to a UEFI loader: the 'MZ' magic, and
; e_lfanew at 0x3C pointing at the PE header.
; ---------------------------------------------------------------------------
dos_header:
        db      'MZ'
        times   0x3C-($-$$) db 0
        dd      pe_header               ; e_lfanew

; ---------------------------------------------------------------------------
; PE signature and COFF header.
; ---------------------------------------------------------------------------
pe_header:
        db      'PE', 0, 0

coff_header:
        dw      0x8664                  ; Machine: x86-64
        dw      2                       ; NumberOfSections: .text and .data
        dd      0                       ; TimeDateStamp
        dd      0                       ; PointerToSymbolTable
        dd      0                       ; NumberOfSymbols
        dw      opt_header_end - opt_header      ; SizeOfOptionalHeader (0xF0)
        ; 0x0001 RELOCS_STRIPPED     - we are position independent, there is no
        ;                              .reloc section and none is needed
        ; 0x0002 EXECUTABLE_IMAGE
        ; 0x0004 LINE_NUMS_STRIPPED
        ; 0x0008 LOCAL_SYMS_STRIPPED
        ; 0x0020 LARGE_ADDRESS_AWARE
        ; 0x0200 DEBUG_STRIPPED
        dw      0x022F                  ; Characteristics

; ---------------------------------------------------------------------------
; Optional header, PE32+ flavour.
; ---------------------------------------------------------------------------
opt_header:
        dw      0x020B                  ; Magic: PE32+
        db      0                       ; MajorLinkerVersion
        db      0                       ; MinorLinkerVersion
        dd      text_size               ; SizeOfCode
        dd      data_raw_size           ; SizeOfInitializedData
        dd      bss_size                ; SizeOfUninitializedData
        dd      efi_main                ; AddressOfEntryPoint
        dd      text_start              ; BaseOfCode
        dq      IMAGE_BASE              ; ImageBase
        dd      SECT_ALIGN              ; SectionAlignment
        dd      FILE_ALIGN              ; FileAlignment
        dw      0, 0                    ; OperatingSystemVersion
        dw      0, 0                    ; ImageVersion
        dw      0, 0                    ; SubsystemVersion
        dd      0                       ; Win32VersionValue
        dd      image_size              ; SizeOfImage
        dd      headers_size            ; SizeOfHeaders
        dd      0                       ; CheckSum (unused by UEFI)
        dw      10                      ; Subsystem: EFI application
        dw      0                       ; DllCharacteristics: none. Deliberately
                                        ; not NX_COMPAT and not DYNAMIC_BASE.
        dq      0x10000                 ; SizeOfStackReserve
        dq      0x10000                 ; SizeOfStackCommit
        dq      0x10000                 ; SizeOfHeapReserve
        dq      0x10000                 ; SizeOfHeapCommit
        dd      0                       ; LoaderFlags
        dd      16                      ; NumberOfRvaAndSizes
        times   16 dq 0                 ; the sixteen data directories, all empty
opt_header_end:

; ---------------------------------------------------------------------------
; Section table.
;
; Two sections, not one. A single read-write-execute section risks tripping
; OVMF's image-protection policy, which would fault on our first write to a
; variable; splitting code from data avoids the class entirely.
; ---------------------------------------------------------------------------
section_table:
        ; .text - code, execute, read
        db      '.text', 0, 0, 0
        dd      text_size               ; VirtualSize
        dd      text_start              ; VirtualAddress
        dd      text_size               ; SizeOfRawData
        dd      text_start              ; PointerToRawData (== RVA)
        dd      0                       ; PointerToRelocations
        dd      0                       ; PointerToLinenumbers
        dw      0                       ; NumberOfRelocations
        dw      0                       ; NumberOfLinenumbers
        dd      0x60000020              ; CODE | EXECUTE | READ

        ; .data - initialised data, read, write. VirtualSize covers the BSS,
        ; which the loader zero-fills for us, so none of it sits in the file.
        db      '.data', 0, 0, 0
        dd      data_virt_size          ; VirtualSize (initialised + BSS)
        dd      data_start              ; VirtualAddress
        dd      data_raw_size           ; SizeOfRawData (initialised only)
        dd      data_start              ; PointerToRawData (== RVA)
        dd      0                       ; PointerToRelocations
        dd      0                       ; PointerToLinenumbers
        dw      0                       ; NumberOfRelocations
        dw      0                       ; NumberOfLinenumbers
        dd      0xC0000040              ; INITIALIZED_DATA | READ | WRITE

        align   FILE_ALIGN, db 0
headers_size    equ     $ - $$

; ===========================================================================
; .text
; ===========================================================================
text_start:

; The loader - efi_main from the firmware to the handover, serial, paging,
; the IDT, the disk's read path, SHA-256 and their constants (spec decision
; 4, plan decision 10). Its own file, frozen at ring 8a item 16b.
%include "stage8/loader.asm"

; ---------------------------------------------------------------------------
; seed_main - the seed from the handover on: the i8042 drained, the
; thirteenth line, the notebook replayed, the prompt, and the main loop.
; The loader's efi_main jumps here after the i8042's init.
; ---------------------------------------------------------------------------



seed_main:
.drain:                                 ; stale bytes in the output buffer
        in      al, 0x64                ; would fire the moment we sti
        test    al, 1
        jz      .drained
        in      al, 0x60
        jmp     .drain
.drained:

        lea     rsi, [msg_kbd]          ; line thirteen; after this the channel
        call    serial_puts             ; carries only the raw echo
        call    molt_ready              ; ring 8a: S8: lines raw from here
        mov     qword [human_tsc], 0    ; ring 9b: a human byte counts from the ready line on
        call    hand_handoff            ; ring 9b: the chooser's handoff, read once (HANDS.md 8.7)
        call    hands_walk              ; ring 9b: hands off or on, before the notebook is shown (6.4)

        ; The machine's memory, drawn on the console - and only the console -
        ; immediately above the first prompt (plan decisions 2 and 3).
        call    notebook_replay
        call    console_prompt
        mov     eax, [ms_any]           ; ring 8b: orders only on a boot whose
        mov     [orders_on], eax        ; notebook held a molt note at boot
        cmp     dword [part_loaded], 0  ; ring 8a: a part loaded, the loop polls
        jne     part_loop

        ; -------------------------------------------------------------------
        ; The main loop - the screen's one owner. The interrupt handler only
        ; buffers scancodes; every glyph is drawn here.
        ;
        ; Amendment A1: never hlt while the ring holds data. With interrupts
        ; off, look at the ring; only if it is empty, sti and hlt back to
        ; back - the sti shadow carries a pending interrupt into the hlt's
        ; wake instead of letting it fire uselessly before the hlt sleeps.
        ; -------------------------------------------------------------------
main_loop:
        call    five_check              ; ring 9b: a try's five minutes (HANDS.md 5.4)
        cmp     dword [orders_on], 0    ; ring 8b: the serial order line
        je      .no_orders
        call    order_poll
.no_orders:
        ; The eighteenth line (GLASS.md): once, serial only, the first time
        ; the mouse's packet counter is above zero.
        cmp     dword [mouse_announced], 0
        jne     .announced
        cmp     qword [obs_page + OBS_PACKETS], 0
        je      .announced
        mov     dword [mouse_announced], 1
        lea     rsi, [msg_mouse]
        call    serial_raw_puts
.announced:
        cli
        mov     eax, [kbd_tail]
        cmp     eax, [kbd_head]
        jne     .have
        mov     eax, [mse_tail]
        cmp     eax, [mse_head]
        jne     .have_mouse
        cmp     dword [trial_active], 0
        jne     .trial_turn             ; a sitting watches the clock (TRIALS.md)
        cmp     dword [app_running], 0
        jne     .app_turn               ; an app never lets the loop sleep
        cmp     dword [orders_on], 0    ; ring 8b: polled, as part_loop is
        jne     .poll_turn
        cmp     dword [sd_watch], 0     ; ring 9b: a try's clock is watched (five_check)
        jne     .poll_turn
        sti                             ; the shadow: no interrupt lands
        hlt                             ; between these two instructions
        jmp     main_loop
.poll_turn:
        sti
        pause
        jmp     main_loop
.have_mouse:
        sti
        call    mouse_next              ; one packet out of the ring
        test    al, al
        jz      main_loop
        call    click_dispatch          ; its presses, if any (ring 6c)
        jmp     main_loop
.app_turn:
        sti
        call    app_step_maybe          ; its step, if 10 ms have passed
        pause
        jmp     main_loop
.trial_turn:
        sti
        call    trial_step              ; the pause's end, the rest's end
        pause
        jmp     main_loop
.have:
        sti
        call    kbd_next                ; AL = the next translated key, or 0
        test    al, al
        jz      main_loop
        movzx   ebx, al
        call    handle_key
        jmp     main_loop

; handle_key - EBX = one translated key: a printable with Shift applied, 13
; Enter, 8 Backspace, 9 Tab, 0x1B Esc. Ring 6a's main-loop body, lifted out
; so that a click's synthetic keys take the identical path a typed key
; takes (ring 6c, plan decision 7): the tee, the journal, the parse, the
; app. Returns when the key has been acted on. Clobbers registers freely.
handle_key:
        cmp     dword [order_typing], 0 ; ring 8b: an order's own keys are not
        jne     .not_a_human            ; a human's
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [order_last_key], rax
.not_a_human:
        ; In a sitting (TRIALS.md): every key is counted and dropped, but Esc
        ; aborts the sitting.
        cmp     dword [trial_active], 0
        je      .not_trial
        cmp     dword [trial_state], TS_QUESTION    ; ring 8t: the preference key
        jne     .trial_key                          ; (TRIALS2.md, the sitting's end)
        call    trial2_answer
        ret
.trial_key:
        cmp     bl, 0x1B
        jne     .done
        call    trial_abort
        ret
.not_trial:
        ; With an app running (GLASS.md, "Running an app"): Esc closes it
        ; whoever has the keys; Tab moves the keys; with the app in focus
        ; every other key is the app's; with the prompt in focus the key
        ; takes the prompt's path below.
        cmp     dword [app_running], 0
        je      .prompt_key
        cmp     bl, 0x1B
        je      .app_close
        cmp     bl, 9
        je      .toggle_focus
        cmp     qword [obs_page + OBS_FOCUS], FOCUS_APP
        jne     .prompt_key
        mov     edi, ebx
        call    app_key
        call    photon_mark
        ret
.app_close:
        call    app_close
        call    photon_mark
        ret
.toggle_focus:
        xor     qword [obs_page + OBS_FOCUS], 1
        call    choices_update
        call    photon_mark
        ret

.prompt_key:
        ; Ring 9b (HANDS.md 6.1): a human key - typed, or a human click's - on
        ; the hands' line first empties it (6.7); then the key acts. The
        ; hands' own keys and a molt order's are not a human's (the order has
        ; already emptied the line).
        cmp     dword [line_len], 0
        je      .line_mine
        cmp     dword [line_hands], 0
        je      .line_mine
        cmp     dword [hand_typing], 0
        jne     .line_mine
        cmp     dword [order_typing], 0
        jne     .line_mine
        call    line_empty              ; preserves everything
.line_mine:
        cmp     bl, 13
        je      .enter
        cmp     bl, 8
        je      .backspace
        cmp     bl, 0x1B                ; Esc at the prompt does nothing - it
        je      .done                   ; is an app's way home, not ours
        cmp     bl, 9                   ; Tab with no app: nothing
        je      .done

        ; A printable: into the line buffer if there is room (a key beyond
        ; the cap is ignored - not echoed, not drawn - so the screen and the
        ; disk always agree), one byte to the wire, and the tee draws the
        ; glyph over the cursor cell; the cursor moves on behind it.
        mov     eax, [line_len]
        cmp     dword [hand_typing], 0  ; ring 9b: a hands' line holds at most
        je      .cap                    ; HANDS_MAX bytes (HANDS.md 6.2); the
        cmp     eax, HANDS_MAX          ; printable is not taken, and the keys
        jb      .cap                    ; order stops with full (5.1)
        mov     dword [hand_full], 1
        ret
.cap:
        cmp     eax, NOTE_MAX
        jae     .done
        test    eax, eax                ; ring 9b: the line is whoever's first
        jnz     .owned                  ; byte this is (HANDS.md 6.1)
        mov     edx, [hand_typing]
        mov     [line_hands], edx
.owned:
        lea     rdx, [line_buf]
        mov     [rdx + rax], bl
        inc     dword [line_len]
        mov     al, bl
        call    echo_putc               ; ring 9b: the console alone while hands are off (6.8)
        call    draw_cursor
        call    photon_mark
        ret
.enter:
        call    erase_cursor            ; the block would linger at line end
        mov     rax, [key_stamp]        ; time-to-done starts here (obs tt)
        mov     [enter_stamp], rax
        mov     al, 13                  ; Enter echoes CRLF...
        call    echo_putc
        mov     al, 10
        call    echo_putc
        call    photon_mark             ; the new line IS Enter's echo: the
                                        ; photon is stamped here, never after a
                                        ; wait that has its own counter (w, tt)
        ; The forgiving marker parse (GERMLINE.md, "What is a question, what
        ; is a request"): leading spaces skipped, "?" asks, "!" requests,
        ; anything else is a note on Stage 3's path. Nothing after this
        ; reaches the wire.
        call    parse_marker            ; EAX = 0, '?' or '!'; RSI, ECX = the body
        cmp     eax, '?'
        je      .question
        cmp     eax, '!'
        je      .request
        cmp     dword [line_len], 0     ; ring 8t (TRIALS2.md, Amendment 1): Enter on an
        jne     .not_empty              ; empty prompt line while trial two is in
        call    t2_in_progress          ; progress is "! trial 2", its refusals included
        test    eax, eax
        jz      .not_empty
        call    trial2_start
        ret
.not_empty:
        call    line_is_reserved        ; A1: a line beginning "trial " is never a
        test    eax, eax                ; note - the journal's prefix is the machine's
        jnz     .reserved
        call    line_is_molt            ; ring 8a: nor "molt "
        test    eax, eax
        jz      .not_molt
        lea     rsi, [msg_molt_reserved]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        mov     dword [line_len], 0
        jmp     finish_line
.not_molt:
        call    line_is_hands           ; ring 9b: nor an owner's line beginning
        test    eax, eax                ; "hands: " (HANDS.md 6.2)
        jz      .journal
        lea     rsi, [msg_hands_reserved]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        mov     dword [line_len], 0
        jmp     finish_line
.reserved:
        lea     rsi, [msg_reserved]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        mov     dword [line_len], 0
        jmp     finish_line
.journal:
        call    hands_typed             ; ring 9b: a hands' line after "hands: typed " (6.2)
        call    notebook_append         ; ...the line goes to disk, and only
        call    console_prompt          ; then a new prompt, console-only
        ret
.question:
        call    ask_question            ; console-only, then the prompt
        ret
.request:
        call    bang_line               ; undo, a launch, or the broker; then the prompt
        ret
.backspace:
        mov     eax, [cur_col]          ; only within this line's typed text -
        cmp     eax, [prompt_min]       ; at the prompt there is nothing to
        jbe     .done                   ; erase, so the key is not accepted
        cmp     dword [line_len], 0     ; the buffer follows the screen
        je      .bs_draw
        dec     dword [line_len]
.bs_draw:
        call    erase_cursor
        mov     al, 8
        call    echo_putc               ; the tee steps back and erases
        call    draw_cursor
        call    photon_mark
.done:
        ret

; click_dispatch - mse_cur holds the packet mouse_next popped. Every button
; newly pressed counts one click; a left press on the choices row within an
; item's text is a hit and does what the item's key does, through
; handle_key, with the press's stamp as the key's stamp (GLASS.md, "The
; click on the choices row"); a launch item acts only on an empty prompt
; line (A3). A press in the app panel while an app runs is item 12's.
; Clobbers registers freely.
click_dispatch:
        movzx   eax, byte [mse_cur + ME_PRESSED]
        test    al, al
        jz      .ret
        mov     ecx, eax
.count:                                 ; each pressed bit is one click
        test    cl, 1
        jz      .counted
        inc     qword [obs_page + OBS_CLICKS]
.counted:
        shr     ecx, 1
        jnz     .count
        mov     rdx, [mse_cur + ME_STAMP]
        mov     [key_stamp], rdx
        mov     edx, [mse_cur + ME_CELL]
        mov     ebx, edx
        shr     ebx, 16                 ; the row
        movzx   ecx, dx                 ; the column
        cmp     dword [trial_active], 0 ; in a sitting the press is the trial's
        je      .not_trial              ; (TRIALS.md, "A press")
        test    al, 1
        jz      .ret
        call    trial_press             ; EBX = the row, ECX = the column
        ret
.not_trial:
        mov     edx, [scr_rows]
        sub     edx, 2
        cmp     ebx, edx                ; the choices row, R-2 ...
        je      .row
        inc     edx
        cmp     ebx, edx                ; ... or its margin, R-1: a press there is
        jne     .not_row                ; judged by its column as one on R-2
.row:                                   ; (item 12c - Fitts: the edge hits the target)
        test    al, 1                   ; button 1 clicks the row
        jz      .ret
        call    choices_hit             ; EAX = kind or 0, EDX = the argument
        test    eax, eax
        jz      .ret
        cmp     eax, HIT_LAUNCH
        je      .launch
        inc     qword [obs_page + OBS_HITS]
        mov     ebx, edx                ; the item's key, as if typed
        call    handle_key
        ret
.launch:
        cmp     dword [line_len], 0     ; only on an empty prompt line
        jne     .ret
        inc     qword [obs_page + OBS_HITS]
        mov     r12d, edx               ; the home entry's index
        mov     ebx, '!'
        call    handle_key
        mov     ebx, ' '
        call    handle_key
        lea     r13, [home_table]
        mov     eax, r12d
        shl     eax, 8
        add     r13, rax
        mov     r14d, APP_NAME_MAX
.name:
        movzx   ebx, byte [r13]
        test    ebx, ebx
        jz      .named
        call    handle_key
        inc     r13
        dec     r14d
        jnz     .name
.named:
        mov     ebx, 13
        call    handle_key
        ret
.not_row:
        call    click_panel             ; item 12: point, for an app that has it
.ret:
        ret

; click_panel - EBX = the row, ECX = the column, AL = the pressed bits: a
; press in the app panel while an app runs calls point(row, col, button)
; for each button newly pressed - 1 left, 2 right, 3 middle - with the row
; and column relative to the panel, when the app announces point; a
; four-callback app is clicked on without effect (GLASS.md, "An app is
; five callbacks, when it says so"). Clobbers registers freely.
click_panel:
        cmp     dword [app_running], 0
        je      .ret
        cmp     dword [app_has_point], 0
        je      .ret
        mov     edx, ebx
        sub     edx, 2                  ; the panel begins at screen row 2
        js      .ret
        cmp     edx, [app_rows]
        jae     .ret
        mov     esi, ecx
        sub     esi, [con_cols]         ; and at the conversation's right edge
        js      .ret
        cmp     esi, [app_cols]
        jae     .ret
        mov     r12d, edx               ; the panel row
        mov     r13d, esi               ; the panel column
        mov     r14d, eax               ; the pressed bits
        mov     r15d, 1                 ; the button number
.button:
        test    r14d, 1
        jz      .next
        inc     qword [obs_page + OBS_HITS]
        mov     edi, r12d
        mov     esi, r13d
        mov     edx, r15d
        mov     eax, CB_POINT
        ; Nothing survives a call into grown code but memory and the stack
        ; (GLASS.md: an app may clobber every register but RSP; app_call
        ; restores RSP from saved_rsp, so what is pushed here is still here
        ; after). The loop's state rides the stack, whatever a fixture
        ; happens to preserve (Cowork's pre-oracle review, item 12b).
        push    r12
        push    r13
        push    r14
        push    r15
        call    app_call
        pop     r15
        pop     r14
        pop     r13
        pop     r12
.next:
        shr     r14d, 1
        inc     r15d
        cmp     r15d, 3
        jbe     .button
.ret:
        ret

; choices_hit - ECX = a column of row R-2: EAX = the item's kind (HIT_KEY or
; HIT_LAUNCH) with EDX = its argument, or EAX = 0 for a gap or the tail.
; Clobbers RSI, R8.
choices_hit:
        mov     r8d, [hit_count]
        lea     rsi, [hit_table]
.item:
        test    r8d, r8d
        jz      .miss
        movzx   eax, word [rsi + HT_FIRST]
        cmp     ecx, eax
        jb      .next
        movzx   eax, word [rsi + HT_LAST]
        cmp     ecx, eax
        ja      .next
        movzx   eax, byte [rsi + HT_KIND]
        movzx   edx, byte [rsi + HT_ARG]
        ret
.next:
        add     rsi, HIT_ENTRY
        dec     r8d
        jmp     .item
.miss:
        xor     eax, eax
        ret

; hit_reset - an empty table; hit_add - EAX = first column, EDX = last
; column, CL = kind, CH = argument: one more entry. Preserve everything.
hit_reset:
        mov     dword [hit_count], 0
        ret
hit_add:
        push    rsi
        push    rax
        cmp     dword [hit_count], HIT_MAX
        jae     .full
        lea     rsi, [hit_table]
        push    rax
        mov     eax, [hit_count]
        shl     eax, 3
        add     rsi, rax
        pop     rax
        mov     [rsi + HT_FIRST], ax
        mov     [rsi + HT_LAST], dx
        mov     [rsi + HT_KIND], cl
        mov     [rsi + HT_ARG], ch
        inc     dword [hit_count]
.full:
        pop     rax
        pop     rsi
        ret

; photon_mark - a key has been acted on (GLASS.md, "Input-to-photon"): its
; stamp becomes the pending echo unless one is already pending, so the
; glass core credits the frame that paints it. Preserves everything.
photon_mark:
        push    rax
        cmp     qword [obs_page + OBS_ECHO_PENDING], 0
        jne     .pending
        mov     rax, [key_stamp]
        mov     [obs_page + OBS_ECHO_STAMP], rax
        mov     qword [obs_page + OBS_ECHO_PENDING], 1
.pending:
        pop     rax
        ret

; kbd_next - the keyboard's consumer, factored out of the main loop (plan
; decision 8) so a running component's poll_key sees exactly what the prompt
; would: pops scancodes from the ring until one translates, and returns it
; in AL - a printable with Shift applied, 13 Enter, 8 Backspace, 0x1B Esc -
; or 0 with the ring empty. The handler still only buffers; this is the one
; consumer, on the BSP. Preserves everything but RAX.
kbd_next:
        push    rbx
        push    rdx
.again:
        mov     eax, [kbd_tail]
        cmp     eax, [kbd_head]
        je      .none
        lea     rdx, [kbd_ring]         ; pop one scancode
        movzx   ebx, byte [rdx + rax]
        lea     rdx, [kbd_stamps]       ; and its stamp: the last one popped
        mov     rdx, [rdx + rax*8]      ; before a key translates is the key's
        mov     [key_stamp], rdx
        inc     eax
        and     eax, KBD_RING_SIZE - 1
        mov     [kbd_tail], eax

        ; An 0xE0 prefix marks an extended key; the byte after it would
        ; otherwise read as an ordinary make code (E0 53, keypad Delete,
        ; would print '.'), so the prefix swallows its successor.
        cmp     dword [kbd_e0], 0
        je      .no_pending
        mov     dword [kbd_e0], 0
        jmp     .again
.no_pending:
        cmp     bl, 0xE0
        jne     .not_e0
        mov     dword [kbd_e0], 1
        jmp     .again
.not_e0:
        ; Shift is a state, not a key: both Shift keys' make and break codes
        ; set and clear it, and select which table translates what follows.
        ; (E0 2A, the fake shift around some extended keys, is already
        ; swallowed by the prefix rule above.)
        cmp     bl, 0x2A                ; LShift make
        je      .shift_down
        cmp     bl, 0x36                ; RShift make
        je      .shift_down
        cmp     bl, 0xAA                ; LShift break
        je      .shift_up
        cmp     bl, 0xB6                ; RShift break
        je      .shift_up
        test    bl, 0x80                ; other break codes: ignored
        jnz     .again

        lea     rdx, [scan1_map]        ; set 1, US, unshifted...
        cmp     dword [kbd_shift], 0
        je      .translate
        lea     rdx, [scan1_shift_map]  ; ...or shifted
.translate:
        movzx   eax, byte [rdx + rbx]
        test    al, al
        jz      .again                  ; not a key this stage listens to
        inc     qword [obs_page + OBS_KEYS]
        pop     rdx
        pop     rbx
        ret
.shift_down:
        mov     dword [kbd_shift], 1
        jmp     .again
.shift_up:
        mov     dword [kbd_shift], 0
        jmp     .again
.none:
        xor     eax, eax
        pop     rdx
        pop     rbx
        ret

; tsc_calibrate - count time-stamp ticks across one PIT wait of 10 ms, and
; keep the rate per millisecond and the reading at boot. A rate of zero (a
; TSC that does not run, in some future twin) is clamped to one so that a
; division can never fault. Clobbers RAX, RBX, RDX.
tsc_calibrate:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [tsc_boot], rax
        mov     rbx, rax
        mov     ax, PIT_10MS
        call    pit_wait
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, rbx
        xor     edx, edx
        mov     ebx, 10
        div     rbx                     ; ticks per millisecond
        test    rax, rax
        jnz     .keep
        mov     eax, 1
.keep:
        mov     [tsc_per_ms], rax
        ret

; ticks_ms - RAX = milliseconds since boot, from the calibrated TSC.
; Clobbers RDX. The service table's fourth entry calls straight here.
ticks_ms:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [tsc_boot]
        xor     edx, edx
        div     qword [tsc_per_ms]
        ret

; ---------------------------------------------------------------------------
; The PIC and the keyboard interrupt.
;
; Both PICs are remapped - the master to 0x20-0x27, the slave to 0x28-0x2F:
; left at the reset default of 0x08, a spurious or stray IRQ would land on a
; CPU exception vector and read as a double fault. Every line is masked
; except IRQ1, the cascade IRQ2 and IRQ12 - the keyboard and the mouse, both
; on the i8042 (ring 6c). The timer stays masked; nothing in this stage
; wants it.
; ---------------------------------------------------------------------------

; pic_init - the classic two-chip initialisation, with a POST-port breather
; between writes for old silicon's sake (QEMU does not need it; Stage 7 might).
pic_init:
        push    rax
        mov     al, 0x11                ; ICW1: initialise, ICW4 to follow
        out     0x20, al
        out     0x80, al
        out     0xA0, al
        out     0x80, al
        mov     al, 0x20                ; ICW2 master: vectors 0x20-0x27
        out     0x21, al
        out     0x80, al
        mov     al, 0x28                ; ICW2 slave: vectors 0x28-0x2F
        out     0xA1, al
        out     0x80, al
        mov     al, 0x04                ; ICW3 master: a slave hangs off IRQ2
        out     0x21, al
        out     0x80, al
        mov     al, 0x02                ; ICW3 slave: cascade identity 2
        out     0xA1, al
        out     0x80, al
        mov     al, 0x01                ; ICW4: 8086 mode
        out     0x21, al
        out     0x80, al
        out     0xA1, al
        out     0x80, al
        mov     al, 0xF9                ; OCW1 master: IRQ1 and the cascade IRQ2 open
        out     0x21, al
        mov     al, 0xEF                ; OCW1 slave: IRQ12 open (ring 6c)
        out     0xA1, al
        pop     rax
        ret

; The i8042 interrupts (ring 6c, GLASS.md "The device"): IRQ1 and IRQ12
; enter one body, i8042_service, which reads the status byte first and,
; while the output buffer is full, takes one byte and routes it by status
; bit 5 - clear, the keyboard's ring; set, the mouse's packet machine. A
; handler that finds the buffer empty (the other vector's drain took its
; byte) does nothing but EOI. The handlers own nothing but the rings'
; heads; the main loop and the glass core own everything else.
irq1_entry:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    r8
        call    i8042_service
        mov     al, 0x20                ; EOI to the master; IRQ1 is its line
        out     0x20, al
        pop     r8
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        iretq

irq12_entry:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    r8
        call    i8042_service
        mov     al, 0x20                ; EOI to the slave, then the master
        out     0xA0, al
        out     0x20, al
        pop     r8
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        iretq

i8042_service:
.next:
        in      al, 0x64
        test    al, 1                   ; output buffer full?
        jz      .done
        mov     bl, al                  ; the status byte
        rdtsc                           ; ring 9b: a human byte's time, where it is read
        mov     [human_tsc], eax        ; (HANDS.md 1): three instructions
        mov     [human_tsc + 4], edx
        in      al, 0x60                ; reading the byte is the acknowledge
        test    bl, 0x20                ; bit 5: the byte is the mouse's
        jnz     .mouse
        call    kbd_push
        jmp     .next
.mouse:
        call    mouse_byte
        jmp     .next
.done:
        ret

; kbd_push - AL = a scancode: into the keyboard ring with its stamp, the
; ring's high-water kept. Ring 6a's IRQ1 body, unchanged but for its name.
; Single producer, single consumer, one writer per index - no lock.
kbd_push:
        mov     ebx, [kbd_head]
        mov     edx, ebx
        inc     edx
        and     edx, KBD_RING_SIZE - 1
        cmp     edx, [kbd_tail]         ; ring full: drop the byte rather than
        je      .done                   ; overwrite what the loop has not read
        lea     rdx, [kbd_ring]
        mov     [rdx + rbx], al
        ; The stamp beside the scancode (GLASS.md, "Input-to-photon"): the
        ; TSC the moment the key arrived, kept in a ring of its own with the
        ; same index, so the consumer can hand it on with the key.
        mov     ecx, ebx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        lea     rdx, [kbd_stamps]
        mov     [rdx + rcx*8], rax
        mov     ebx, [kbd_head]
        inc     ebx
        and     ebx, KBD_RING_SIZE - 1
        mov     [kbd_head], ebx
        sub     ebx, [kbd_tail]         ; the ring's occupancy now ...
        and     ebx, KBD_RING_SIZE - 1
        cmp     rbx, [obs_page + OBS_KEYS_HW]
        jbe     .done                   ; ... and its high-water mark
        mov     [obs_page + OBS_KEYS_HW], rbx
.done:
        ret

; mouse_byte - AL = a byte from the mouse: the three-byte packet machine
; (GLASS.md, "The packet"). Phase 0 wants bit 3 set - a byte without it is
; dropped and counted in resyncs - and records the packet's stamp; the third
; byte completes the packet: the deltas applied to the position, clamped to
; the mode, the cell word stored last as one u64, the buttons and the
; presses, one packet counted, the stamp made pending if none is, and one
; entry into the mouse ring. Runs in the handler, so the cursor is live
; whatever the boot processor is doing.
mouse_byte:
        inc     qword [obs_page + OBS_MOUSE_BYTES]
        mov     ecx, [mse_phase]
        test    ecx, ecx
        jnz     .later
        test    al, 0x08                ; byte 0 always has bit 3 set
        jnz     .first
        inc     qword [obs_page + OBS_RESYNCS]
        ret
.first:
        mov     [mse_pkt], al
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [mse_stamp0], rax
        mov     dword [mse_phase], 1
        ret
.later:
        lea     rdx, [mse_pkt]          ; lea first: [label + reg] cannot be
        mov     [rdx + rcx], al         ; RIP-relative (CLAUDE.md)
        inc     ecx
        mov     [mse_phase], ecx
        cmp     ecx, 3
        jb      .ret
        mov     dword [mse_phase], 0

        ; dx: byte 1 as a signed byte; x clamped to the console's cells,
        ; 0 .. 16C-1 - not the mode: a mode is not a whole number of cells,
        ; and a cell word naming a column the console lacks would draw past
        ; the screen and leave ghosts (item 12c, the oracle's finding).
        movsx   rax, byte [mse_pkt + 1]
        mov     rcx, [obs_page + OBS_PTR_X]
        add     rcx, rax
        test    rcx, rcx
        jns     .x_low_ok
        xor     ecx, ecx
.x_low_ok:
        mov     eax, [scr_cols]
        shl     eax, 4
        dec     eax
        cmp     rcx, rax
        jbe     .x_ok
        mov     rcx, rax
.x_ok:
        mov     [obs_page + OBS_PTR_X], rcx
        ; dy: byte 2 as a signed byte, positive upwards; y clamped to 0 .. 16R-1.
        movsx   rax, byte [mse_pkt + 2]
        mov     rdx, [obs_page + OBS_PTR_Y]
        sub     rdx, rax
        test    rdx, rdx
        jns     .y_low_ok
        xor     edx, edx
.y_low_ok:
        mov     eax, [scr_rows]
        shl     eax, 4
        dec     eax
        cmp     rdx, rax
        jbe     .y_ok
        mov     rdx, rax
.y_ok:
        mov     [obs_page + OBS_PTR_Y], rdx
        ; The cell word, stored after both positions: the glass reads only it.
        shr     rdx, 4
        shl     rdx, 16
        shr     rcx, 4
        or      rdx, rcx
        mov     [obs_page + OBS_PTR_CELL], rdx
        mov     r8d, edx                ; the cell, for the ring entry

        ; The buttons held, and the presses: bits set now that were clear.
        movzx   eax, byte [mse_pkt]
        and     eax, 7
        mov     ecx, [mse_prev]
        mov     [mse_prev], eax
        mov     [obs_page + OBS_BUTTONS], rax
        not     ecx
        and     ecx, eax                ; CL = pressed
        inc     qword [obs_page + OBS_PACKETS]

        ; The stamp awaiting its frame: the first byte's, unless one is pending.
        cmp     qword [obs_page + OBS_PTR_PENDING], 0
        jne     .pending
        mov     rdx, [mse_stamp0]
        mov     [obs_page + OBS_PTR_STAMP], rdx
        mov     qword [obs_page + OBS_PTR_PENDING], 1
.pending:
        ; The ring entry: dropped when full, the high-water kept.
        mov     ebx, [mse_head]
        mov     edx, ebx
        inc     edx
        and     edx, MSE_RING_SIZE - 1
        cmp     edx, [mse_tail]
        je      .ret
        shl     ebx, 4                  ; * MSE_ENTRY
        lea     rsi, [mse_ring]
        add     rsi, rbx
        mov     rbx, [mse_stamp0]
        mov     [rsi + ME_STAMP], rbx
        mov     [rsi + ME_CELL], r8d
        mov     [rsi + ME_BUTTONS], al
        mov     [rsi + ME_PRESSED], cl
        mov     word [rsi + ME_PRESSED + 1], 0
        mov     [mse_head], edx
        sub     edx, [mse_tail]
        and     edx, MSE_RING_SIZE - 1
        cmp     rdx, [obs_page + OBS_MOUSE_HW]
        jbe     .ret
        mov     [obs_page + OBS_MOUSE_HW], rdx
.ret:
        ret

; mouse_next - the boot processor's consumer: pops one entry of the mouse
; ring into mse_cur and returns AL = 1, or AL = 0 with the ring empty.
; Preserves everything but RAX.
mouse_next:
        push    rsi
        push    rdi
        push    rcx
        mov     eax, [mse_tail]
        cmp     eax, [mse_head]
        je      .none
        mov     ecx, eax
        shl     ecx, 4
        lea     rsi, [mse_ring]
        add     rsi, rcx
        lea     rdi, [mse_cur]
        mov     ecx, MSE_ENTRY
        rep     movsb
        inc     eax
        and     eax, MSE_RING_SIZE - 1
        mov     [mse_tail], eax
        mov     eax, 1
        jmp     .out
.none:
        xor     eax, eax
.out:
        pop     rcx
        pop     rdi
        pop     rsi
        ret

; irq7_spurious - a spurious IRQ7 gets no EOI: the PIC does not consider it
; in service. Only IRQ1 and the cascade are unmasked on the master, so a
; real IRQ7 cannot occur.
irq7_spurious:
        iretq

; irq15_spurious - a spurious IRQ15 on the slave: the cascade was real, so
; the master gets its EOI and the slave none.
irq15_spurious:
        push    rax
        mov     al, 0x20
        out     0x20, al
        pop     rax
        iretq

; ---------------------------------------------------------------------------
; The i8042 configured cold, and the mouse (ring 6c, GLASS.md "The device";
; ring 7c, the cold init - stage7/spec.md). All of it polled with
; interrupts off at boot, before the ready line. Every wait is bounded and
; every failure named: the controller's - a self-test not answered by 0x55,
; a command byte not answered, an input buffer that never empties - is an
; ERR: line and a halt; the mouse's - no ACK, no 0xAA, no ID - is the line
; "i8042: mouse none" and the boot goes on, a keyboard-only machine being a
; machine. The two lines carry their own prefix so no S7: count moves.
; ---------------------------------------------------------------------------

; i8042_wait_ibf - spin until the input buffer is empty (bounded); a
; controller that never empties it is a named halt.
i8042_wait_ibf:
        push    rax
        push    rcx
        mov     ecx, 0x10000
.w:     in      al, 0x64
        test    al, 2
        jz      .ok
        dec     ecx
        jnz     .w
        lea     rsi, [err_i8042_ibf]
        call    serial_err
.ok:    pop     rcx
        pop     rax
        ret

; i8042_cmd - AL = a controller command, to port 0x64.
i8042_cmd:
        call    i8042_wait_ibf
        out     0x64, al
        ret

; i8042_data - AL = a byte for the controller or the device it addresses.
i8042_data:
        call    i8042_wait_ibf
        out     0x60, al
        ret

; i8042_read - one byte from the output buffer, waited for up to
; I8042_WAIT_TRIES x 10 ms: AL = the byte, AH = the status byte it came
; with, CF clear; or CF set on a timeout. Clobbers RCX.
i8042_read:
        mov     ecx, I8042_WAIT_TRIES
.poll:
        in      al, 0x64
        test    al, 1
        jnz     .got
        mov     ax, PIT_10MS
        call    pit_wait
        dec     ecx
        jnz     .poll
        stc
        ret
.got:
        mov     ah, al
        in      al, 0x60
        clc
        ret

; i8042_read_mouse - as i8042_read, but a byte the keyboard sent meanwhile
; (status bit 5 clear) is dropped and the wait goes on: only the mouse's
; answer comes back. Clobbers RCX.
i8042_read_mouse:
        call    i8042_read
        jc      .out
        test    ah, 0x20
        jz      i8042_read_mouse
.out:
        ret

; i8042_drain - read and drop whatever the output buffer holds.
i8042_drain:
        in      al, 0x64
        test    al, 1
        jz      .done
        in      al, 0x60
        jmp     i8042_drain
.done:
        ret

; mouse_cmd - AL = a command for the mouse: D4 to 0x64, the byte to 0x60,
; then the mouse's ACK (FA) awaited. CF set on a timeout or anything but
; an ACK. Clobbers RAX, RCX.
mouse_cmd:
        push    rax
        mov     al, 0xD4
        call    i8042_cmd
        pop     rax
        call    i8042_data
        call    i8042_read_mouse
        jc      .out
        cmp     al, 0xFA
        je      .ack
        stc
        ret
.ack:
        clc
.out:
        ret

; mouse_init - the cold init: both ports off, drained; the controller's
; self-test (0xAA, answered 0x55 - or a named halt), both ports off again
; and the buffer drained (the self-test may re-enable them), its line; the
; command byte read AFTER the self-test (which may reset it), bits 0 and 1
; set (both interrupts), 4 and 5 cleared (both ports enabled), the rest
; kept (translation above all), written and read back; the auxiliary port
; enabled; the mouse reset (FA AA and its ID), defaults, reporting enabled,
; and its line - or "i8042: mouse none" and mouse_id 0; drained. The
; pointer starts at the screen's centre. Records i8042_cmd (as read after
; the self-test, as written) and mouse_id in the obs page. Clobbers RAX,
; RCX, RDX, RSI.
mouse_init:
        mov     eax, [fb_width]
        shr     eax, 1
        mov     [obs_page + OBS_PTR_X], rax
        mov     edx, [fb_height]
        shr     edx, 1
        mov     [obs_page + OBS_PTR_Y], rdx
        shr     rdx, 4
        shl     rdx, 16
        shr     rax, 4
        or      rdx, rax
        mov     [obs_page + OBS_PTR_CELL], rdx

        mov     al, 0xAD                ; the keyboard port off
        call    i8042_cmd
        mov     al, 0xA7                ; the auxiliary port off
        call    i8042_cmd
        call    i8042_drain
        mov     al, 0xAA                ; the controller's self-test (ring 7c)
        call    i8042_cmd
        call    i8042_read
        jc      .self_test_failed       ; no answer within the bound
        cmp     al, 0x55
        jne     .self_test_failed       ; an answer that is not "passed"
        ; Ring 7c item 15 (Cowork's pre-oracle review): on some real
        ; controllers the self-test resets the controller and re-enables
        ; both ports, and a device's power-on byte (the keyboard's 0xAA,
        ; the mouse's 0xAA 0x00) can then sit in the output buffer ahead
        ; of the command byte - the 0x20 read below would take a device
        ; byte as the command byte, clear translation and write it back:
        ; a dead keyboard. So both ports off again, and the buffer drained,
        ; before the command byte is read. The twin cannot show the
        ; difference; the rule stands here.
        mov     al, 0xAD                ; the keyboard port off, again
        call    i8042_cmd
        mov     al, 0xA7                ; the auxiliary port off, again
        call    i8042_cmd
        call    i8042_drain
        lea     rsi, [msg_i8042_ok]
        call    serial_puts
        mov     al, 0x20                ; read the command byte - after the
        call    i8042_cmd               ; self-test, which may have reset it
        call    i8042_read
        jc      .no_cmd_byte            ; a controller that passed and then fell silent
        movzx   edx, al                 ; DL = as read
        or      al, 0x03                ; both interrupts on
        and     al, 0xCF                ; both ports enabled
        mov     dh, al                  ; DH = as written
        push    rdx
        push    rax
        mov     al, 0x60                ; write the command byte
        call    i8042_cmd
        pop     rax
        call    i8042_data
        pop     rdx
        mov     [obs_page + OBS_I8042_CMD], rdx
        mov     al, 0x20                ; read it back (GLASS.md: "read back
        call    i8042_cmd               ; with 20") - a confirmation only;
        call    i8042_read              ; i8042_cmd in the page keeps its
                                        ; meaning: as read, as written
        mov     al, 0xA8                ; the auxiliary port enabled
        call    i8042_cmd

        mov     al, 0xFF                ; reset: FA, then AA, then the ID
        call    mouse_cmd
        jc      .no_mouse
        call    i8042_read_mouse
        jc      .no_mouse
        cmp     al, 0xAA
        jne     .no_mouse
        call    i8042_read_mouse
        jc      .no_mouse
        movzx   eax, al
        inc     eax                     ; 1 + the ID byte: 1 for a standard mouse
        mov     [obs_page + OBS_MOUSE_ID], rax
        mov     al, 0xF6                ; defaults
        call    mouse_cmd
        jc      .mouse_lost
        mov     al, 0xF4                ; enable reporting
        call    mouse_cmd
        jc      .mouse_lost
        lea     rsi, [msg_mouse_ok]
        call    serial_puts
.done:
        call    i8042_drain
        ret
.mouse_lost:                            ; answered its reset, then not: the page tells the truth
        mov     qword [obs_page + OBS_MOUSE_ID], 0
.no_mouse:
        lea     rsi, [msg_mouse_none]   ; a line, not an error: the boot goes on
        call    serial_puts
        jmp     .done
.self_test_failed:
        lea     rsi, [err_i8042_self]
        call    serial_err
.no_cmd_byte:
        lea     rsi, [err_i8042_cmd]
        call    serial_err

; ---------------------------------------------------------------------------
; Virtio on PCI - two devices now (plan decision 9): the disk from Stage 3
; and the NIC that arrives at item 10. Each has a DEVICE BLOCK in BSS (the
; VIO_* offsets at the top of the file) holding its BDF, its four modern
; capability regions, the notify multiplier, and one queue block per
; virtqueue; every routine below takes the block in RBP. Only the BSP ever
; calls any of this: one owner per device.
;
; PCI configuration space is read the plain way, mechanism #1 through ports
; 0xCF8/0xCFC: OVMF leaves ECAM unprogrammed here, and the legacy ports are
; always there for bus 0. The modern capability regions sit wherever the
; firmware put the BARs - on this machine both at 768 GB, the NIC's at
; 0xC000000000 and the disk's at 0xC000004000, above the 4 GB identity map
; and above the first PML4 entry - so they are mapped at runtime, uncached,
; by map_mmio_2m. Nothing is assumed about an address: it is read from the
; BAR the capability names, per device.
; ---------------------------------------------------------------------------

%define PCI_VENDOR_VIRTIO   0x1AF4
%define PCI_DEV_NET_TRANS   0x1000      ; transitional virtio-net
%define PCI_DEV_NET_MODERN  0x1041      ; modern-only virtio-net
%define VIRTIO_PCI_CAP      0x09        ; the vendor-specific capability id
%define VCAP_COMMON         1
%define VCAP_NOTIFY         2
%define VCAP_ISR            3
%define VCAP_DEVICE         4

; edid_read - the display's preferred mode (GLASS.md, "The screen"). Scans
; bus 0 for a device of class 0x0300 (display, VGA-compatible), reads the
; 128 bytes at its BAR2 one byte at a time, requires the EDID header and a
; non-zero pixel clock in the first detailed timing descriptor, and takes
; the preferred width and height out of it. Prints line two either way.
; Called before the GOP mode loop, boot services still up (the BAR is
; mapped by the firmware's tables). Clobbers registers freely.
edid_read:
        mov     dword [edid_w], 0
        mov     dword [edid_h], 0
        mov     dword [edid_mode], -1
        xor     esi, esi                ; device number
.dev:
        cmp     esi, 32
        jae     .none
        mov     ebx, esi
        shl     ebx, 11                 ; bus 0, function 0
        xor     ecx, ecx
        call    pci_cfg_read32
        cmp     ax, 0xFFFF
        je      .next_dev               ; nothing in this slot
        mov     ecx, 0x0C
        call    pci_cfg_read32          ; header type in bits 16-23
        mov     r9d, 1                  ; functions to look at
        test    eax, 1 << 23            ; multi-function
        jz      .fns
        mov     r9d, 8
.fns:
        xor     r8d, r8d                ; function number
.fn:
        mov     ebx, esi
        shl     ebx, 11
        mov     eax, r8d
        shl     eax, 8
        or      ebx, eax
        xor     ecx, ecx
        call    pci_cfg_read32
        cmp     ax, 0xFFFF
        je      .next_fn
        mov     r10d, eax               ; device:vendor, kept for the guard
        mov     ecx, 0x08
        call    pci_cfg_read32          ; class code in bits 31..8
        shr     eax, 16
        cmp     ax, 0x0300
        jne     .next_fn
        ; The EDID guard (ring 7c, spec decision 3): BAR2 is an EDID only on
        ; QEMU's VGA (vendor 0x1234, device 0x1111). Any other display -
        ; Intel's, whose BAR2 is its graphics aperture - is "edid none", and
        ; the mode loop keeps the highest mode by area, Stage 1's rule.
        cmp     r10d, EDID_QEMU_VGA
        jne     .none
        mov     ecx, 0x18               ; BAR2
        call    pci_cfg_read32
        test    al, 1
        jnz     .next_fn                ; an I/O BAR is not it
        and     eax, ~0xF
        test    eax, eax
        jz      .next_fn
        mov     [edid_bar], eax
        mov     esi, eax                ; below 4 GB: a 32-bit BAR
        lea     rdi, [edid_buf]
        mov     ecx, EDID_BYTES
        rep     movsb                   ; byte reads, the region's own width
        lea     rsi, [edid_buf]
        cmp     byte [rsi], 0
        jne     .none
        cmp     dword [rsi + 1], 0xFFFFFFFF
        jne     .none
        cmp     word [rsi + 5], 0xFFFF
        jne     .none
        cmp     byte [rsi + 7], 0
        jne     .none
        cmp     word [rsi + EDID_DTD1], 0        ; pixel clock zero: not a timing
        je      .none
        movzx   eax, byte [rsi + EDID_DTD1 + 2]
        movzx   edx, byte [rsi + EDID_DTD1 + 4]
        shr     edx, 4
        shl     edx, 8
        or      eax, edx                ; horizontal active
        movzx   ecx, byte [rsi + EDID_DTD1 + 5]
        movzx   edx, byte [rsi + EDID_DTD1 + 7]
        shr     edx, 4
        shl     edx, 8
        or      ecx, edx                ; vertical active
        test    eax, eax
        jz      .none
        test    ecx, ecx
        jz      .none
        mov     [edid_w], eax
        mov     [edid_h], ecx
        lea     rsi, [msg_edid]
        call    serial_puts
        call    serial_putdec
        mov     al, 'x'
        call    serial_putc
        mov     eax, ecx
        call    serial_putdec
        lea     rsi, [msg_crlf]
        call    serial_puts
        ret
.next_fn:
        inc     r8d
        cmp     r8d, r9d
        jb      .fn
.next_dev:
        inc     esi
        jmp     .dev
.none:
        mov     dword [edid_w], 0
        mov     dword [edid_h], 0
        lea     rsi, [msg_edid_none]
        call    serial_puts
        ret

; pci_scan - one pass over bus 0, devices 0-31, every function of a
; multi-function device, recording the first virtio-net (1000 or 1041) into
; nic_dev (the BDF and the found flag), the first AHCI controller (class
; 0x010601) into ahci_bdf, and the first Intel class-0200 function whose
; device id is in e1k_ids into e1k_bdf (WIRE.md). Called once. Preserves
; everything.
pci_scan:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    r8
        push    r9
        push    r10
        push    rbp
        xor     esi, esi                ; device number
.dev:
        cmp     esi, 32
        jae     .done
        mov     ebx, esi
        shl     ebx, 11                 ; bus 0, function 0
        xor     ecx, ecx
        call    pci_cfg_read32
        cmp     ax, 0xFFFF
        je      .next_dev               ; nothing in this slot
        mov     ecx, 0x0C
        call    pci_cfg_read32          ; header type in bits 16-23
        mov     edx, 1                  ; functions to look at
        test    eax, 1 << 23            ; bit 7 of the header type: multi-function
        jz      .fns
        mov     edx, 8
.fns:
        xor     r8d, r8d                ; function number
.fn:
        mov     ebx, esi
        shl     ebx, 11
        mov     eax, r8d
        shl     eax, 8
        or      ebx, eax
        xor     ecx, ecx
        call    pci_cfg_read32          ; vendor | device<<16
        cmp     ax, 0xFFFF
        je      .next_fn
        cmp     ax, PCI_VENDOR_VIRTIO
        jne     .not_virtio
        shr     eax, 16
        lea     rbp, [nic_dev]
        cmp     ax, PCI_DEV_NET_TRANS
        je      .match
        cmp     ax, PCI_DEV_NET_MODERN
        jne     .next_fn
        jmp     .match
.not_virtio:
        mov     r9d, eax                ; vendor | device<<16, kept for the NIC
        mov     ecx, 0x08
        call    pci_cfg_read32          ; class code in bits 31:8
        shr     eax, 8
        cmp     eax, AHCI_CLASS         ; the AHCI controller, by class (DISK.md)
        je      .ahci
        cmp     eax, E1K_CLASS          ; an Ethernet controller: Intel, and one of ours?
        jne     .next_fn
        cmp     r9w, PCI_VENDOR_INTEL
        jne     .next_fn
        shr     r9d, 16
        lea     r10, [e1k_ids]
        xor     ecx, ecx
.e1k_id:
        cmp     r9w, [r10 + rcx*2]
        je      .e1k_hit
        inc     ecx
        cmp     ecx, E1K_ID_COUNT
        jb      .e1k_id
        jmp     .next_fn
.e1k_hit:
        cmp     dword [e1k_found], 0
        jne     .next_fn                ; the first e1000e wins
        mov     [e1k_bdf], ebx
        mov     [e1k_idx], ecx          ; which id: 0 the 82574L, 1 and 2 the PCH parts (item 18)
        mov     dword [e1k_found], 1
        jmp     .next_fn
.ahci:
        cmp     dword [ahci_found], 0
        jne     .next_fn                ; the first controller wins
        mov     [ahci_bdf], ebx
        mov     dword [ahci_found], 1
        jmp     .next_fn
.match:
        cmp     dword [rbp + VIO_FOUND], 0
        jne     .next_fn                ; first of each kind wins
        mov     [rbp + VIO_BDF], ebx
        mov     dword [rbp + VIO_FOUND], 1
.next_fn:
        inc     r8d
        cmp     r8d, edx
        jb      .fn
.next_dev:
        inc     esi
        jmp     .dev
.done:
        pop     rbp
        pop     r10
        pop     r9
        pop     r8
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret

; vio_attach - RBP = a device block the scan filled. Owns the device (command
; register), walks its capabilities, maps each modern region wherever the
; firmware put it and records the four addresses and the notify multiplier
; in the block. Every failure is a named ERR: line. Called once per device
; with interrupts off; clobbers registers freely.
vio_attach:
        mov     ebx, [rbp + VIO_BDF]

        ; Command register: memory space on, bus mastering on (the device
        ; cannot DMA our rings without it), INTx off (we poll, and the line
        ; must never be asserted into a PIC that has only IRQ1 unmasked).
        ; The status half of this dword is write-1-to-clear, so only the
        ; command half is written back.
        mov     ecx, 0x04
        call    pci_cfg_read32
        and     eax, 0xFFFF
        or      eax, PCI_CMD_MEMORY | PCI_CMD_MASTER | PCI_CMD_INTX_OFF
        call    pci_cfg_write32

        ; The capability list, walked from the pointer at 0x34. Bounded, so
        ; a looping list is a message rather than a hang.
        mov     ecx, 0x04
        call    pci_cfg_read32
        test    eax, 1 << 20            ; status bit 4: a capability list exists
        jz      .no_caps
        mov     ecx, 0x34
        call    pci_cfg_read32
        and     eax, 0xFC
        mov     r12d, eax               ; this capability's offset
        mov     r13d, 48                ; the bound
.cap:
        test    r12d, r12d
        jz      .caps_done
        dec     r13d
        jz      .caps_done
        mov     ecx, r12d
        call    pci_cfg_read32          ; id | next<<8 | cap_len<<16 | cfg_type<<24
        mov     r15d, eax
        shr     r15d, 8
        and     r15d, 0xFC              ; the next capability
        cmp     al, VIRTIO_PCI_CAP
        jne     .cap_next
        shr     eax, 24                 ; cfg_type
        test    eax, eax
        jz      .cap_next
        cmp     eax, VCAP_DEVICE
        ja      .cap_next               ; type 5 (PCI cfg access) and unknown types
        mov     r8d, eax

        ; First of each type wins: a slot already filled is left alone. The
        ; four slots are consecutive in the block, indexed by cfg_type.
        cmp     qword [rbp + VIO_COMMON - 8 + r8*8], 0
        jne     .cap_next

        lea     ecx, [r12 + 4]
        call    pci_cfg_read32
        movzx   r9d, al                 ; the BAR this capability lives in
        cmp     r9d, 5
        ja      .bad_bar
        lea     ecx, [r12 + 8]
        call    pci_cfg_read32
        mov     r10d, eax               ; offset within the BAR
        lea     ecx, [r12 + 12]
        call    pci_cfg_read32
        mov     r11d, eax               ; length of the region

        ; The BAR itself: a memory BAR, 32- or 64-bit, low four bits masked.
        lea     ecx, [r9*4 + 0x10]
        call    pci_cfg_read32
        test    eax, 1
        jnz     .bar_io
        mov     edx, eax
        and     eax, 0xFFFFFFF0
        mov     rdi, rax
        and     edx, 6
        cmp     edx, 4                  ; type 2 in bits 2:1 - a 64-bit BAR
        jne     .bar32
        add     ecx, 4
        call    pci_cfg_read32
        shl     rax, 32
        or      rdi, rax
.bar32:
        add     rdi, r10                ; RDI = the region's physical address

        ; Map the page holding its first byte and the page holding its last,
        ; uncached, wherever they are.
        mov     rax, rdi
        call    map_mmio_2m
        lea     rax, [rdi + r11 - 1]
        call    map_mmio_2m

        mov     [rbp + VIO_COMMON - 8 + r8*8], rdi     ; common, notify, isr, device
        cmp     r8d, VCAP_NOTIFY
        jne     .cap_next
        lea     ecx, [r12 + 16]
        call    pci_cfg_read32
        mov     [rbp + VIO_NMULT], eax
.cap_next:
        mov     r12d, r15d
        jmp     .cap
.caps_done:
        cmp     qword [rbp + VIO_COMMON], 0
        je      .no_caps
        cmp     qword [rbp + VIO_NOTIFY], 0
        je      .no_caps
        cmp     qword [rbp + VIO_DEVICE], 0
        je      .no_caps
        ret
.no_caps:
        lea     rsi, [err_vio_cap]
        call    serial_err
.bad_bar:
.bar_io:
        lea     rsi, [err_bar_io]
        call    serial_err

; The common configuration structure (virtio 1.1, 4.1.4.3). Every field is
; accessed at exactly its own width, and the 64-bit ones as two 32-bit
; halves: the spec says so, and QEMU enforces it (Stage 3 plan decision 12).
%define VC_DEV_FEAT_SEL     0x00        ; u32
%define VC_DEV_FEAT         0x04        ; u32
%define VC_DRV_FEAT_SEL     0x08        ; u32
%define VC_DRV_FEAT         0x0C        ; u32
%define VC_NUM_QUEUES       0x12        ; u16
%define VC_STATUS           0x14        ; u8
%define VC_Q_SELECT         0x16        ; u16
%define VC_Q_SIZE           0x18        ; u16
%define VC_Q_ENABLE         0x1C        ; u16
%define VC_Q_NOTIFY_OFF     0x1E        ; u16
%define VC_Q_DESC           0x20        ; u64
%define VC_Q_DRIVER         0x28        ; u64
%define VC_Q_DEVICE         0x30        ; u64

%define VS_ACKNOWLEDGE      1
%define VS_DRIVER           2
%define VS_DRIVER_OK        4
%define VS_FEATURES_OK      8
%define VF_VERSION_1_HI     1           ; feature bit 32 = bit 0 of the high word

; vio_negotiate - RBP = block, ECX = the feature bits 0-31 this driver wants,
; EDX = bits 32-63 (VERSION_1 among them, always). Reset, ACKNOWLEDGE,
; DRIVER; the device must offer VERSION_1 and every wanted bit, nothing else
; is accepted; FEATURES_OK written and read back. Only the modern interface
; is spoken: a device without VERSION_1 is a message, not a fallback.
; DRIVER_OK is set by vio_driver_ok once the queues exist. Clobbers
; registers freely.
vio_negotiate:
        mov     rdi, [rbp + VIO_COMMON]

        mov     byte [rdi + VC_STATUS], 0       ; reset
        mov     r8d, 100000
.reset_wait:
        cmp     byte [rdi + VC_STATUS], 0       ; the device says so by reading 0
        je      .reset_done
        pause
        dec     r8d
        jnz     .reset_wait
        lea     rsi, [err_vio_reset]
        call    serial_err
.reset_done:
        mov     byte [rdi + VC_STATUS], VS_ACKNOWLEDGE
        mov     byte [rdi + VC_STATUS], VS_ACKNOWLEDGE | VS_DRIVER

        mov     dword [rdi + VC_DEV_FEAT_SEL], 1
        mov     eax, [rdi + VC_DEV_FEAT]        ; feature bits 32-63
        test    eax, VF_VERSION_1_HI
        jz      .no_v1
        and     eax, edx
        cmp     eax, edx                ; every wanted high bit offered?
        jne     .missing
        mov     dword [rdi + VC_DEV_FEAT_SEL], 0
        mov     eax, [rdi + VC_DEV_FEAT]        ; feature bits 0-31
        and     eax, ecx
        cmp     eax, ecx                ; every wanted low bit offered?
        jne     .missing

        mov     dword [rdi + VC_DRV_FEAT_SEL], 0
        mov     [rdi + VC_DRV_FEAT], ecx
        mov     dword [rdi + VC_DRV_FEAT_SEL], 1
        mov     [rdi + VC_DRV_FEAT], edx
        mov     byte [rdi + VC_STATUS], VS_ACKNOWLEDGE | VS_DRIVER | VS_FEATURES_OK
        movzx   eax, byte [rdi + VC_STATUS]
        test    eax, VS_FEATURES_OK             ; the device must leave it set
        jz      .not_ok
        ret
.no_v1:
        lea     rsi, [err_vio_v1]
        call    serial_err
.missing:
        lea     rsi, [err_vio_missing]
        call    serial_err
.not_ok:
        lea     rsi, [err_vio_feat]
        call    serial_err

; vq_init - RBP = block, ECX = the queue number, RSI = its descriptor table,
; RDI = its available ring, R8 = its used ring (all 4 KB aligned in BSS; the
; identity map makes their linear addresses the physical ones the device is
; given). Takes the queue's size from the device, hands the three rings over
; as 32-bit halves, enables the queue, finds its doorbell, and sets
; NO_INTERRUPT - we poll, always. The queue block in the device block is
; filled. Clobbers registers freely.
vq_init:
        mov     eax, ecx
        imul    eax, VQ_BLK
        lea     r9, [rbp + VIO_Q]
        add     r9, rax                 ; R9 = this queue's block
        mov     r10, [rbp + VIO_COMMON]

        mov     [r10 + VC_Q_SELECT], cx
        movzx   eax, word [r10 + VC_Q_SIZE]
        test    eax, eax
        jz      .bad_size
        cmp     eax, VQ_MAX
        ja      .bad_size
        lea     edx, [rax - 1]
        test    eax, edx                ; a power of two shares no bit with itself minus one
        jnz     .bad_size
        mov     [r9 + Q_SIZE], eax
        mov     [r9 + Q_MASK], edx
        mov     [r9 + Q_DESC], rsi
        mov     [r9 + Q_AVAIL], rdi
        mov     [r9 + Q_USED], r8

        mov     rax, rsi
        mov     [r10 + VC_Q_DESC], eax
        shr     rax, 32
        mov     [r10 + VC_Q_DESC + 4], eax
        mov     rax, rdi
        mov     [r10 + VC_Q_DRIVER], eax
        shr     rax, 32
        mov     [r10 + VC_Q_DRIVER + 4], eax
        mov     rax, r8
        mov     [r10 + VC_Q_DEVICE], eax
        shr     rax, 32
        mov     [r10 + VC_Q_DEVICE + 4], eax

        mov     word [r10 + VC_Q_ENABLE], 1

        movzx   eax, word [r10 + VC_Q_NOTIFY_OFF]
        imul    eax, dword [rbp + VIO_NMULT]
        add     rax, [rbp + VIO_NOTIFY]
        mov     [r9 + Q_DOORBELL], rax

        mov     word [rdi], VQ_AVAIL_NO_INT     ; we poll; never interrupt
        mov     dword [r9 + Q_LAST_USED], 0
        ret
.bad_size:
        lea     rsi, [err_vq_size]
        call    serial_err

; vio_driver_ok - RBP = block. The queues exist; tell the device so.
; Preserves everything.
vio_driver_ok:
        push    rdi
        mov     rdi, [rbp + VIO_COMMON]
        mov     byte [rdi + VC_STATUS], VS_ACKNOWLEDGE | VS_DRIVER | VS_FEATURES_OK | VS_DRIVER_OK
        pop     rdi
        ret

; gpt_write - DISK.md's table written over the open blank disk, one sector
; a command: LBA 0 the protective MBR, LBA 1 the header, LBAs 2-33 the
; entry array (entries 0 and 1 from the document's bytes, the rest zero),
; LBAs N-33 .. N-2 the array again, LBA N-1 the backup header; then sector
; 0 of each partition written as zeros, so both stores format themselves
; on this boot; then "S7: gpt written". A disk too small for the two
; partitions is a named error before anything is written. Clobbers
; registers freely.
gpt_write:
        mov     eax, [ahci_sectors]
        cmp     eax, GPT_MIN_SECTORS
        jb      .too_small

        lea     rdi, [gpt_sec0]         ; LBA 0: the protective MBR
        mov     ecx, 512 / 8
        xor     eax, eax
        rep     stosq
        lea     rdi, [gpt_sec0]
        mov     byte [rdi + 0x1C0], 0x02        ; starting CHS 00 02 00
        mov     byte [rdi + 0x1C2], 0xEE        ; the protective type
        mov     dword [rdi + 0x1C3], 0x00FFFFFF ; ending CHS FF FF FF, then
        mov     dword [rdi + 0x1C6], 1          ; starting LBA 1
        mov     eax, [ahci_sectors]
        dec     eax
        mov     [rdi + 0x1CA], eax              ; size in LBAs: N - 1 (below 2^32 here)
        mov     word [rdi + 0x1FE], 0xAA55
        mov     eax, VBLK_T_OUT
        xor     ebx, ebx
        call    ahci_rw

        lea     rdi, [gpt_entries]      ; the array: the document's two entries, then zeros
        mov     ecx, GPT_ENTRIES * GPT_ENTRY / 8
        xor     eax, eax
        rep     stosq
        lea     rsi, [gpt_entry_image]
        lea     rdi, [gpt_entries]
        mov     ecx, 256 / 8
        rep     movsq
        lea     rsi, [gpt_entries]
        mov     eax, 0xFFFFFFFF
        mov     ecx, GPT_ENTRIES * GPT_ENTRY
        call    crc32_update
        not     eax
        mov     [gpt_ecrc], eax

        mov     r12d, 1                 ; the primary header: MyLBA 1,
        mov     r13d, [ahci_sectors]    ; AlternateLBA N - 1,
        dec     r13d
        mov     r14d, 2                 ; the entries at 2
        call    gpt_build_header
        mov     eax, VBLK_T_OUT
        mov     ebx, 1
        lea     rdi, [gpt_hdr]
        call    ahci_rw

        mov     ebx, 2                  ; LBAs 2-33
        lea     rdi, [gpt_entries]
.array:
        mov     eax, VBLK_T_OUT
        call    ahci_rw
        add     rdi, 512
        inc     ebx
        cmp     ebx, 2 + GPT_ENTRY_SECTORS
        jb      .array
        mov     ebx, [ahci_sectors]     ; LBAs N-33 .. N-2
        sub     ebx, 33
        lea     rdi, [gpt_entries]
        mov     ecx, GPT_ENTRY_SECTORS
.backup:
        mov     eax, VBLK_T_OUT
        call    ahci_rw
        add     rdi, 512
        inc     ebx
        dec     ecx
        jnz     .backup

        mov     r12d, [ahci_sectors]    ; the backup header: MyLBA N - 1,
        dec     r12d
        mov     r13d, 1                 ; AlternateLBA 1,
        mov     r14d, [ahci_sectors]    ; the entries at N - 33
        sub     r14d, 33
        call    gpt_build_header
        mov     eax, VBLK_T_OUT
        mov     ebx, [ahci_sectors]
        dec     ebx
        lea     rdi, [gpt_hdr]
        call    ahci_rw

        lea     rdi, [sector_buf]       ; sector 0 of each partition, zero
        mov     ecx, 512 / 8
        xor     eax, eax
        rep     stosq
        lea     rdi, [sector_buf]
        mov     eax, VBLK_T_OUT
        mov     ebx, GPT_NOTES_FIRST
        call    ahci_rw
        mov     eax, VBLK_T_OUT
        mov     ebx, GPT_HOME_FIRST
        call    ahci_rw

        lea     rsi, [msg_gpt_written]
        call    serial_puts
        ret
.too_small:
        lea     rsi, [err_disk_small]
        call    serial_err

; gpt_build_header - R12D = MyLBA, R13D = AlternateLBA, R14D = the entry
; array's LBA, gpt_ecrc the array's CRC: DISK.md's header built in gpt_hdr
; with its CRC computed over the 92 bytes with the CRC field zero.
; Clobbers registers freely.
gpt_build_header:
        lea     rdi, [gpt_hdr]
        mov     ecx, 512 / 8
        xor     eax, eax
        rep     stosq
        lea     rdi, [gpt_hdr]
        mov     rax, 'EFI PART'
        mov     [rdi], rax
        mov     dword [rdi + 8], 0x00010000
        mov     dword [rdi + 12], 92
        mov     eax, r12d
        mov     [rdi + 24], rax
        mov     eax, r13d
        mov     [rdi + 32], rax
        mov     qword [rdi + 40], GPT_FIRST_USABLE
        mov     eax, [ahci_sectors]
        sub     eax, GPT_FIRST_USABLE
        mov     [rdi + 48], rax
        lea     rsi, [guid_disk]
        push    rdi
        add     rdi, 56
        mov     ecx, 2
        rep     movsq
        pop     rdi
        mov     eax, r14d
        mov     [rdi + 72], rax
        mov     dword [rdi + 80], GPT_ENTRIES
        mov     dword [rdi + 84], GPT_ENTRY
        mov     eax, [gpt_ecrc]
        mov     [rdi + 88], eax
        mov     rsi, rdi
        mov     eax, 0xFFFFFFFF
        mov     ecx, 92
        call    crc32_update
        not     eax
        mov     [rdi + 16], eax
        ret

; ---------------------------------------------------------------------------
; The home image (stage6/HOME.md, ring 6b), on the home partition now: the
; format is HOME.md's byte for byte, every sector number relative to the
; partition. Always present on a GermOS disk (DISK.md).
; ---------------------------------------------------------------------------

; home_recount - the table in RAM walked: home_valid[i] = 1 for each valid
; entry (HOME.md's rule), home_count = how many, home_next = the next free
; sector (the data's first, or one past the furthest build). Preserves
; nothing but the callee-saved registers.
home_recount:
        push    rbx
        push    r12
        push    r13
        mov     dword [home_count], 0
        mov     dword [home_next], HOME_DATA_FIRST
        xor     r12d, r12d              ; the entry index
.entry:
        lea     rsi, [home_table]
        mov     eax, r12d
        shl     eax, 8
        add     rsi, rax                ; RSI = the entry
        lea     rax, [home_valid]
        mov     byte [rax + r12], 0
        cmp     byte [rsi], 0
        je      .next                   ; an empty slot
        call    home_entry_valid
        test    eax, eax
        jz      .next
        lea     rax, [home_valid]
        mov     byte [rax + r12], 1
        call    is_part_entry           ; ring 8a: a part is not an app
        je      .counted
        inc     dword [home_count]
.counted:
        lea     rdi, [rsi + HE_CUR]
        call    .extend
        lea     rdi, [rsi + HE_PREV]
        cmp     dword [rdi + HB_SIZE], 0
        je      .next
        call    .extend
.next:
        inc     r12d
        cmp     r12d, HOME_ENTRIES
        jb      .entry
        pop     r13
        pop     r12
        pop     rbx
        ret
.extend:                                ; RDI = a build: home_next past it
        mov     eax, [rdi + HB_FIRST]
        add     eax, [rdi + HB_SECTORS]
        cmp     eax, [home_next]
        jbe     .no_extend
        mov     [home_next], eax
.no_extend:
        ret

; home_entry_valid - RSI = a 256-byte entry whose first byte is not zero.
; EAX = 1 if it is valid by HOME.md's rule: a well-formed NUL-padded name,
; a valid current build, an absent or valid previous build, legal choice
; slots, zero padding - else 0. Preserves RSI; clobbers RAX, RCX, RDX,
; RDI, R8-R11.
home_entry_valid:
        movzx   eax, byte [rsi]
        cmp     al, 'a'
        jb      .no
        cmp     al, 'z'
        ja      .no
        mov     ecx, 1
.name:
        cmp     ecx, 32
        jae     .name_done
        movzx   eax, byte [rsi + rcx]
        test    al, al
        jz      .pad
        cmp     al, '-'
        je      .name_ok
        cmp     al, '0'
        jb      .no
        cmp     al, '9'
        jbe     .name_ok
        cmp     al, 'a'
        jb      .no
        cmp     al, 'z'
        ja      .no
.name_ok:
        inc     ecx
        jmp     .name
.pad:
        inc     ecx
        cmp     ecx, 32
        jae     .name_done
        cmp     byte [rsi + rcx], 0
        jne     .no
        jmp     .pad
.name_done:
        lea     rdi, [rsi + HE_CUR]
        mov     r8d, 1                  ; required
        call    home_build_valid
        test    eax, eax
        jz      .no
        lea     rdi, [rsi + HE_PREV]
        xor     r8d, r8d                ; may be absent
        call    home_build_valid
        test    eax, eax
        jz      .no
        lea     rdi, [rsi + HE_CHOICES]
        call    choices_valid
        test    eax, eax
        jz      .no
        mov     ecx, HE_PAD
.zero:
        cmp     byte [rsi + rcx], 0
        jne     .no
        inc     ecx
        cmp     ecx, HOME_ENTRY
        jb      .zero
        mov     eax, 1
        ret
.no:
        xor     eax, eax
        ret

; home_build_valid - RDI = a build's fields (size, first, sectors, zero,
; hash); R8D = 1 if the build must be present. EAX = 1 if absent (every
; field zero) when allowed, or present and valid: the size 16 to the cap,
; the sector count ceil(size / 512), the zero field zero, the extent from
; the data's first sector and within the capacity. Clobbers RAX, RCX, RDX.
home_build_valid:
        mov     eax, [rdi + HB_SIZE]
        test    eax, eax
        jnz     .present
        test    r8d, r8d
        jnz     .no
        mov     ecx, 4
.absent:
        cmp     dword [rdi + rcx], 0
        jne     .no
        add     ecx, 4
        cmp     ecx, HB_BYTES
        jb      .absent
        mov     eax, 1
        ret
.present:
        cmp     eax, BLOB_HDR
        jb      .no
        cmp     eax, COMP_BLOB_MAX
        ja      .no
        mov     edx, eax
        add     edx, 511
        shr     edx, 9                  ; ceil(size / 512)
        cmp     edx, [rdi + HB_SECTORS]
        jne     .no
        cmp     dword [rdi + HB_ZERO], 0
        jne     .no
        mov     ecx, [rdi + HB_FIRST]
        cmp     ecx, HOME_DATA_FIRST
        jb      .no
        add     ecx, edx
        jc      .no
        cmp     ecx, [part_home + PART_SECTORS]
        ja      .no
        mov     eax, 1
        ret
.no:
        xor     eax, eax
        ret

; home_install - the frame in the region has been checked and carries
; installed 1 (HOME.md, "What becomes an app on disk"): the blob's tail
; zeroed to the sector boundary, its sectors written from the next free
; one, its SHA-256 taken, the table entry made (the first empty slot) or
; replaced (the current build becoming the previous), that table sector
; written, the table recounted, and "installed <name>" on the console.
; With no home image, or no room, the app is not kept, the console says
; so, an error is counted - and the app runs anyway: it passed the twin.
; Clobbers registers freely.
home_install:
        lea     rsi, [comp_region + COMP_RX_OFF + 4]    ; the content
        lea     r14, [rsi + APPH_NAME]                  ; the name
        cmp     dword [home_present], 0
        je      .no_home
        mov     r12d, [rsi + APPH_LEN]                  ; L, the size
        lea     rdi, [comp_region + APP_BLOB_OFF]
        add     rdi, r12
        mov     ecx, r12d
        neg     ecx
        and     ecx, 511                                ; bytes to the boundary
        xor     eax, eax
        rep     stosb
        mov     r13d, r12d
        add     r13d, 511
        shr     r13d, 9                                 ; the sectors
        mov     eax, [home_next]
        add     eax, r13d
        jc      .full
        cmp     eax, [part_home + PART_SECTORS]
        ja      .full
        call    home_find_entry                         ; EAX = the entry, or -1
        cmp     eax, -1
        jne     .replace
        call    home_free_slot
        cmp     eax, -1
        je      .full
        mov     r15d, eax
        call    home_entry_addr                         ; RDI = the entry
        push    rdi
        mov     ecx, HOME_ENTRY / 8
        xor     eax, eax
        rep     stosq                                   ; a fresh entry, zero
        pop     rdi
        mov     rsi, r14
        mov     ecx, APP_NAME_MAX
        rep     movsb                                   ; the name in
        jmp     .write_blob
.replace:
        mov     r15d, eax
        call    home_entry_addr
        lea     rsi, [rdi + HE_CUR]                     ; the current build
        add     rdi, HE_PREV                            ; becomes the previous
        mov     ecx, HB_BYTES / 8
        rep     movsq
.write_blob:
        mov     ebx, [home_next]
        lea     rdi, [comp_region + APP_BLOB_OFF]
        mov     ecx, r13d
.sector:
        mov     eax, VBLK_T_OUT
        call    home_rw
        add     rdi, 512
        inc     ebx
        dec     ecx
        jnz     .sector
        lea     rsi, [comp_region + APP_BLOB_OFF]       ; the digest
        mov     rcx, r12
        lea     rdi, [sha_digest]
        call    sha256
        call    home_entry_addr                         ; R15D = the entry
        mov     [rdi + HE_CUR + HB_SIZE], r12d
        mov     eax, [home_next]
        mov     [rdi + HE_CUR + HB_FIRST], eax
        mov     [rdi + HE_CUR + HB_SECTORS], r13d
        mov     dword [rdi + HE_CUR + HB_ZERO], 0
        push    rdi
        lea     rsi, [sha_digest]
        add     rdi, HE_CUR + HB_SHA
        mov     ecx, 4
        rep     movsq
        pop     rdi
        lea     rsi, [comp_region + COMP_RX_OFF + 4 + APPH_CHOICES]
        add     rdi, HE_CHOICES
        mov     ecx, APP_CHOICES * APP_CHOICE_BYTES
        rep     movsb                                   ; the frame's slots
        call    home_write_entry_sector                 ; only now: the blob is on disk
        call    home_recount                            ; the row is rebuilt when the app closes
        lea     rsi, [msg_installed]
        mov     rdx, r14
        lea     rcx, [msg_empty]
        call    home_say
        ret
.full:
        lea     rsi, [msg_home_full]
        mov     rdx, r14
        lea     rcx, [msg_not_kept]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        ret
.no_home:
        lea     rsi, [msg_no_home]
        mov     rdx, r14
        lea     rcx, [msg_not_kept]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        ret

; home_entry_addr - R15D = an entry index: RDI = its address in the table.
home_entry_addr:
        lea     rdi, [home_table]
        mov     eax, r15d
        shl     eax, 8
        add     rdi, rax
        ret

; home_write_entry_sector - R15D = an entry index: the table sector holding
; it written through. Clobbers RAX, RBX, RDI.
home_write_entry_sector:
        mov     eax, r15d
        shr     eax, 1
        lea     ebx, [rax + HOME_TABLE_FIRST]
        shl     eax, 9
        lea     rdi, [home_table]
        add     rdi, rax
        mov     eax, VBLK_T_OUT
        call    home_rw
        ret

; home_find_entry - R14 = a 32-byte NUL-padded name: EAX = the index of the
; valid entry with that name, or -1. Clobbers RAX, RCX, RSI, RDI, R8.
home_find_entry:
        xor     r8d, r8d
.entry:
        lea     rax, [home_valid]
        cmp     byte [rax + r8], 0
        je      .next
        lea     rsi, [home_table]
        mov     eax, r8d
        shl     eax, 8
        add     rsi, rax
        mov     rdi, r14
        mov     ecx, APP_NAME_MAX
        repe    cmpsb
        jne     .next
        mov     eax, r8d
        ret
.next:
        inc     r8d
        cmp     r8d, HOME_ENTRIES
        jb      .entry
        mov     eax, -1
        ret

; home_free_slot - EAX = the first entry that is not valid (empty, or
; invalid and so overwritable), or -1. Clobbers RAX, R8.
home_free_slot:
        xor     r8d, r8d
.entry:
        lea     rax, [home_valid]
        cmp     byte [rax + r8], 0
        jne     .next
        mov     eax, r8d
        ret
.next:
        inc     r8d
        cmp     r8d, HOME_ENTRIES
        jb      .entry
        mov     eax, -1
        ret

; home_say - RSI = a NUL-terminated prefix, RDX = a name (32 bytes, NUL
; padded), RCX = a NUL-terminated suffix: "<prefix><name><suffix>" on the
; console, and only the console. The line is finished by whoever prompts
; next. Preserves everything.
home_say:
        push    rax
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        lea     rdi, [say_buf]
.prefix:
        lodsb
        test    al, al
        jz      .name
        stosb
        jmp     .prefix
.name:
        mov     rsi, rdx
        mov     edx, APP_NAME_MAX
.name_byte:
        lodsb
        test    al, al
        jz      .suffix
        stosb
        dec     edx
        jnz     .name_byte
.suffix:
        mov     rsi, rcx
.suffix_byte:
        lodsb
        stosb
        test    al, al
        jnz     .suffix_byte
        lea     rsi, [say_buf]
        call    console_puts
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rax
        ret

; body_is_install - RSI = a request body, ECX = its length: EAX = 1 if it
; is the word "install" alone or followed by a space (PLANS.md: every such
; body is an install, and the strip says so). Preserves RSI, ECX.
body_is_install:
        cmp     ecx, 7
        jb      .no
        push    rsi
        push    rcx
        push    rdi
        lea     rdi, [msg_install_word]
        mov     ecx, 7
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        jne     .no
        cmp     ecx, 7
        je      .yes
        cmp     byte [rsi + 7], ' '
        jne     .no
.yes:
        mov     eax, 1
        ret
.no:
        xor     eax, eax
        ret

; bang_line - RSI = a "!" line's trimmed body, ECX = its length (HOME.md,
; "What a ! line does now"): empty, or anything unknown, takes ring 6a's
; path to the broker (grow_request); "undo install <name>" is the undo;
; a body equal to a valid home entry's name is a launch from the home
; image with nothing on the wire. Each path ends in finish_line, whose
; ret is the caller's. Clobbers registers freely.
bang_line:
        test    ecx, ecx
        jz      grow_request                    ; "nothing to grow"
        call    hands_word                      ; ring 9b: "hands off", "hands on" (HANDS.md 6.4)
        jz      hands_switch
        call    body_ours                       ; ring 8a: the molt words, a part's name
        cmp     eax, 1
        je      molt_word
        cmp     eax, 2
        je      part_refused
        cmp     ecx, 5                          ; "trial" alone: the reserved word
        jne     .not_trial                      ; (TRIALS.md, "A sitting, step by step")
        push    rsi
        push    rcx
        push    rdi
        lea     rdi, [msg_trial_word]
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        je      trial_start
.not_trial:
        cmp     ecx, 7                          ; ring 8t: "trial 2", trial two's word
        jne     .not_trial2                     ; (TRIALS2.md, "A sitting, step by step")
        push    rsi
        push    rcx
        push    rdi
        lea     rdi, [msg_trial2_word]
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        je      trial2_start
.not_trial2:
        cmp     ecx, 13
        jbe     .not_undo                       ; "undo install " and a name
        push    rsi
        push    rcx
        push    rdi
        lea     rdi, [msg_undo_word]
        mov     ecx, 13
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        jne     .not_undo
        add     rsi, 13
        sub     ecx, 13
        jmp     home_undo
.not_undo:
        call    home_lookup_name                ; EAX = the entry, or -1
        cmp     eax, -1
        je      grow_request                    ; the broker, as ring 6a
        mov     r15d, eax
        jmp     home_launch

; home_lookup_name - RSI = a name, ECX = its length: name_buf holds it NUL
; padded (cut at 32), and EAX = the valid entry of that exact name, or -1.
; Preserves RSI and RCX (the body goes on to the broker on a miss);
; clobbers RAX, RDI, R8, R14.
home_lookup_name:
        push    rsi
        push    rcx
        call    .lookup
        pop     rcx
        pop     rsi
        ret
.lookup:
        lea     rdi, [name_buf]
        push    rdi
        mov     eax, ecx
        xor     ecx, ecx
        mov     [rdi], rcx
        mov     [rdi + 8], rcx
        mov     [rdi + 16], rcx
        mov     [rdi + 24], rcx
        mov     ecx, eax
        cmp     ecx, APP_NAME_MAX
        jbe     .copy
        mov     ecx, APP_NAME_MAX
        pop     rdi
        rep     movsb
        mov     eax, -1                         ; longer than a name can be
        ret
.copy:
        pop     rdi
        rep     movsb
        cmp     dword [home_present], 0
        je      .none
        lea     r14, [name_buf]
        call    home_find_entry
        ret
.none:
        mov     eax, -1
        ret

; home_undo - RSI = the name after "undo install ", ECX = its length: the
; entry's two builds swapped and its table sector written, or the reason
; why not. Console only; then finish_line.
home_undo:
        call    app_close_if_running            ; a ! line closes the app first
        call    home_lookup_name
        cmp     eax, -1
        je      .no_app
        mov     r15d, eax
        call    home_entry_addr                 ; RDI = the entry
        cmp     dword [rdi + HE_PREV + HB_SIZE], 0
        je      .no_previous
        push    rdi
        lea     rsi, [rdi + HE_CUR]             ; the current build aside
        lea     rdi, [undo_build]
        mov     ecx, HB_BYTES / 8
        rep     movsq
        pop     rdi
        push    rdi
        lea     rsi, [rdi + HE_PREV]            ; the previous becomes current
        add     rdi, HE_CUR
        mov     ecx, HB_BYTES / 8
        rep     movsq
        pop     rdi
        lea     rsi, [undo_build]               ; and the old current, previous
        add     rdi, HE_PREV
        mov     ecx, HB_BYTES / 8
        rep     movsq
        call    home_write_entry_sector
        call    home_recount
        lea     rsi, [msg_empty]
        lea     rdx, [name_buf]
        lea     rcx, [msg_restored]
        call    home_say
        jmp     finish_line
.no_previous:
        lea     rsi, [msg_empty]
        lea     rdx, [name_buf]
        lea     rcx, [msg_no_previous]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.no_app:
        lea     rsi, [msg_no_app]
        lea     rdx, [name_buf]
        lea     rcx, [msg_empty]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; home_launch - R15D = a valid entry: its current build read from the home
; image into the component region at +128, hashed and checked against the
; entry, a frame header synthesised in the region (kind 2, ABI 2, source
; 0, installed 1, the name, the entry's choices), and the app run exactly
; as a delivered one - with nothing on the wire, and neither grows counter
; moved. A hash mismatch runs nothing and says so. Then finish_line.
home_launch:
        call    app_close_if_running
        call    home_entry_addr                 ; RDI = the entry
        mov     r12d, [rdi + HE_CUR + HB_SIZE]
        mov     ebx, [rdi + HE_CUR + HB_FIRST]
        mov     r13d, [rdi + HE_CUR + HB_SECTORS]
        push    rdi
        lea     rdi, [comp_region + APP_BLOB_OFF]
        mov     ecx, r13d
.sector:
        mov     eax, VBLK_T_IN
        call    home_rw
        add     rdi, 512
        inc     ebx
        dec     ecx
        jnz     .sector
        lea     rsi, [comp_region + APP_BLOB_OFF]
        mov     rcx, r12
        lea     rdi, [sha_digest]
        call    sha256
        pop     rdi
        push    rdi
        lea     rsi, [sha_digest]
        add     rdi, HE_CUR + HB_SHA
        mov     ecx, 32
        repe    cmpsb
        pop     rdi
        jne     .bad_hash
        ; the header, as the wire would have carried it
        push    rdi
        lea     rdi, [comp_region + COMP_RX_OFF]
        mov     eax, r12d
        add     eax, APP_HDR
        mov     [rdi], eax                      ; N, for tidiness
        add     rdi, 4
        mov     ecx, APP_HDR / 8
        xor     eax, eax
        rep     stosq
        pop     rsi                             ; the entry
        lea     rdi, [comp_region + COMP_RX_OFF + 4]
        mov     byte [rdi], APP_KIND
        mov     byte [rdi + APPH_ABI], APP_ABI
        mov     [rdi + APPH_LEN], r12d
        mov     byte [rdi + APPH_INSTALLED], 1
        push    rsi
        push    rdi
        add     rdi, APPH_NAME
        mov     ecx, APP_NAME_MAX
        rep     movsb                           ; the name (RSI at the entry's)
        pop     rdi
        pop     rsi
        add     rsi, HE_CHOICES
        add     rdi, APPH_CHOICES
        mov     ecx, APP_CHOICES * APP_CHOICE_BYTES
        rep     movsb
        mov     dword [launch_home], 1
        call    run_app
        mov     dword [launch_home], 0
        jmp     finish_line
.bad_hash:
        lea     rsi, [msg_empty]
        lea     rdx, [name_buf]
        lea     rcx, [msg_bad_hash]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; ---------------------------------------------------------------------------
; The NIC - a virtio-net device on the same plumbing (plan decision 8). Two
; feature bits, MAC and VERSION_1, nothing else: no mergeable buffers, no
; offloads, no control queue. Queue 0 receives, queue 1 transmits; both
; polled, NO_INTERRUPT set, INTx off. With VERSION_1 every packet carries a
; 12-byte virtio-net header; a receive buffer is one device-writable
; descriptor holding header and frame contiguously, and must hold the whole
; packet since buffers do not merge - 2048 bytes covers 12 + 1514. One
; transmit descriptor in flight, reaped before the next. Only the BSP ever
; touches any of it.
; ---------------------------------------------------------------------------

%define VNET_F_MAC          (1 << 5)    ; the config MAC is valid only if negotiated
%define VNET_CFG_MAC        0           ; the six MAC bytes in device config

; nic_find - the NIC attached and its lines printed, or a named error: the
; e1000e when the scan found one (e1k_attach prints the nic line and the
; link line), else the virtio-net (attached, negotiated, its queues given,
; the nic line - no link line: ring 7a's gate counts on it). nic_kind says
; which driver owns net_send and net_poll. Called once from efi_main after
; the disk is up, interrupts off; clobbers registers freely.
nic_find:
        cmp     dword [e1k_found], 0
        je      .virtio
        mov     dword [nic_kind], NIC_E1000E
        call    e1k_attach
        ret
.virtio:
        lea     rbp, [nic_dev]
        cmp     dword [rbp + VIO_FOUND], 0
        jne     .have
        lea     rsi, [err_no_nic]
        call    serial_err
.have:
        mov     dword [nic_kind], NIC_VIRTIO
        call    vio_attach
        call    nic_negotiate
        call    nic_queue_init
        lea     rsi, [msg_nic]
        call    serial_puts
        call    serial_putmac
        lea     rsi, [msg_crlf]
        call    serial_puts
        ret

; nic_negotiate - MAC | VERSION_1, and the MAC read into nic_mac. Clobbers.
nic_negotiate:
        lea     rbp, [nic_dev]
        mov     ecx, VNET_F_MAC
        mov     edx, VF_VERSION_1_HI
        call    vio_negotiate
        mov     rsi, [rbp + VIO_DEVICE]
        lea     rdi, [nic_mac]
        mov     ecx, 6
.mac:
        mov     al, [rsi + VNET_CFG_MAC]
        mov     [rdi], al
        inc     rsi
        inc     rdi
        dec     ecx
        jnz     .mac
        ret

; nic_queue_init - queue 0 (receive) on the rx rings with every receive
; buffer posted, queue 1 (transmit) on the tx rings, then DRIVER_OK and one
; kick of the receive queue. The receive descriptors are filled once -
; descriptor i always names buffer i - and a buffer is re-posted later by
; putting its descriptor index back in the available ring. Clobbers
; registers freely.
nic_queue_init:
        lea     rbp, [nic_dev]
        xor     ecx, ecx
        lea     rsi, [nic_rx_desc]
        lea     rdi, [nic_rx_avail]
        lea     r8, [nic_rx_used]
        call    vq_init
        mov     ecx, 1
        lea     rsi, [nic_tx_desc]
        lea     rdi, [nic_tx_avail]
        lea     r8, [nic_tx_used]
        call    vq_init

        lea     rsi, [nic_rx_desc]
        lea     rdx, [nic_rx_bufs]
        lea     rdi, [nic_rx_avail]
        xor     ecx, ecx
.rx_desc:
        mov     [rsi], rdx                      ; descriptor i: buffer i, whole,
        mov     dword [rsi + 8], NIC_RX_BUF     ; device-writable, no chain
        mov     word [rsi + 12], VQ_DESC_WRITE
        mov     word [rsi + 14], 0
        mov     [rdi + 4 + rcx*2], cx           ; available ring[i] = i
        add     rsi, 16
        add     rdx, NIC_RX_BUF
        inc     ecx
        cmp     ecx, NIC_RX_BUFS
        jb      .rx_desc
        mfence
        mov     word [rdi + 2], NIC_RX_BUFS     ; all of them, at once
        mfence

        ; The one transmit descriptor: the tx buffer, length set per send.
        lea     rsi, [nic_tx_desc]
        lea     rdx, [nic_tx_buf]
        mov     [rsi], rdx
        mov     word [rsi + 12], 0
        mov     word [rsi + 14], 0

        call    vio_driver_ok
        mov     rax, [rbp + VIO_Q + Q_DOORBELL] ; tell the device its buffers exist
        mov     word [rax], 0
        ret

; serial_putmac - the six bytes at nic_mac as lowercase hex pairs, colon
; separated. Preserves everything.
serial_putmac:
        push    rax
        push    rcx
        push    rsi
        lea     rsi, [nic_mac]
        mov     ecx, 6
.pair:
        lodsb
        call    serial_puthex8
        dec     ecx
        jz      .done
        mov     al, ':'
        call    serial_putc
        jmp     .pair
.done:
        pop     rsi
        pop     rcx
        pop     rax
        ret

; serial_puthex8 - AL as two lowercase hex digits. Preserves everything.
serial_puthex8:
        push    rax
        push    rbx
        push    rdx
        mov     dl, al
        lea     rbx, [hex_digits]
        shr     al, 4
        xlatb
        call    serial_putc
        mov     al, dl
        and     al, 15
        xlatb
        call    serial_putc
        pop     rdx
        pop     rbx
        pop     rax
        ret

; ---------------------------------------------------------------------------
; The wire - Ethernet, ARP and IPv4 (plan decisions 6 and 7), the smallest
; honest stack for a world of one on-link peer: the guest is 10.0.2.15, the
; broker is 10.0.2.4, and there is no gateway and no route. Frames are built
; in nic_tx_buf behind the 12-byte virtio-net header and sent one at a time;
; received frames are dispatched by EtherType from the receive buffers and
; the buffers re-posted. Checksums are computed on send and verified on
; receive; a bad one is dropped in silence, exactly as slirp drops ours.
; Only the BSP calls any of this. Everything here clobbers registers freely
; unless it says otherwise.
;
; Offsets inside a frame (Ethernet header first): ETH_* for the header,
; ARP_* for an ARP body at 14, IP_* for an IPv4 header at 14; the transmit
; buffer adds TX_BASE for the virtio header in front.
; ---------------------------------------------------------------------------

%define TX_BASE             VNET_HDR_LEN        ; the Ethernet frame starts here
%define TX_IP               (TX_BASE + 14)      ; the IPv4 header
%define TX_PAYLOAD          (TX_IP + 20)        ; what rides on IPv4 (TCP)

%define ETH_DST             0
%define ETH_SRC             6
%define ETH_TYPE            12
%define ETH_HDR             14
%define ETHTYPE_ARP         0x0608              ; 08 06 in memory order
%define ETHTYPE_IP          0x0008              ; 08 00 in memory order

%define ARP_HTYPE           14
%define ARP_PTYPE           16
%define ARP_HLEN            18
%define ARP_PLEN            19
%define ARP_OPER            20
%define ARP_SHA             22
%define ARP_SPA             28
%define ARP_THA             32
%define ARP_TPA             38
%define ARP_LEN             42
%define ARP_OP_REQUEST      0x0100              ; 00 01 in memory order
%define ARP_OP_REPLY        0x0200              ; 00 02 in memory order

%define IP_VER              14
%define IP_TOS              15
%define IP_TOTLEN           16
%define IP_IDENT            18
%define IP_FRAG             20
%define IP_TTL              22
%define IP_PROTO            23
%define IP_CSUM             24
%define IP_SRC              26
%define IP_DST              30
%define IP_HDR              20
%define IP_PROTO_TCP        6

%define OUR_IP              0x0F02000A          ; 10.0.2.15 in memory order
%define BROKER_IP           0x0402000A          ; 10.0.2.4 in memory order

%define ARP_TRIES           3
%define ARP_WAIT_TICKS      5000                ; x 200 us = one second

; net_send - the Ethernet frame is in nic_tx_buf at TX_BASE; ECX = its
; length. Pads to the 60-byte minimum, counts the bytes, then hands the
; frame to the driver that owns the NIC (nic_kind): e1k_send, or the
; virtio path below - the virtio-net header zeroed, the one transmit
; descriptor given, queue 1 rung, the completion awaited - bounded, a dead
; device being an ERR:, not a hang.
net_send:
        cmp     ecx, 60
        jae     .long_enough
        lea     rdi, [nic_tx_buf + TX_BASE]
        add     rdi, rcx
        push    rcx
        mov     ecx, 60
        sub     ecx, [rsp]
        xor     eax, eax
        rep     stosb                   ; zero the padding
        pop     rcx
        mov     ecx, 60
.long_enough:
        mov     eax, ecx
        add     [obs_page + OBS_BYTES_OUT], rax
        cmp     dword [nic_kind], NIC_E1000E
        je      e1k_send
        lea     rdi, [nic_tx_buf]       ; the virtio-net header: all zero -
        xor     eax, eax                ; no checksum offload, no GSO
        mov     [rdi], rax
        mov     [rdi + 8], eax
        add     ecx, VNET_HDR_LEN

        lea     rbp, [nic_dev]
        lea     r9, [rbp + VIO_Q + VQ_BLK]      ; queue 1's block
        mov     rsi, [r9 + Q_DESC]
        mov     [rsi + 8], ecx          ; descriptor 0: the whole buffer, this long
        mov     word [rsi + 12], 0      ; device-readable, no chain

        mov     rsi, [r9 + Q_AVAIL]     ; publish: ring[idx & mask] = 0, idx++
        movzx   ecx, word [rsi + 2]
        mov     edx, ecx
        and     edx, [r9 + Q_MASK]
        mov     word [rsi + 4 + rdx*2], 0
        mfence
        inc     ecx
        mov     [rsi + 2], cx
        mfence
        mov     rdx, [r9 + Q_DOORBELL]
        mov     word [rdx], 1

        mov     rsi, [r9 + Q_USED]      ; reaped before the next send
        mov     r8d, VQ_POLL_TRIES
.poll:
        movzx   eax, word [rsi + 2]
        cmp     eax, [r9 + Q_LAST_USED]
        jne     .done
        mov     ax, PIT_200US
        call    pit_wait
        dec     r8d
        jnz     .poll
        lea     rsi, [err_nic_tx]
        call    serial_err
.done:
        lfence
        inc     dword [r9 + Q_LAST_USED]
        and     dword [r9 + Q_LAST_USED], 0xFFFF
        ret

; net_poll - every frame the device has delivered since the last look:
; dispatched by EtherType (ARP or IPv4; anything else dropped), then its
; buffer re-posted. Returns EAX = the number of frames taken. Called from
; every wait loop; also safe to call when there is nothing. The driver
; that owns the NIC does the work: e1k_poll, or the virtio path below.
net_poll:
        cmp     dword [nic_kind], NIC_E1000E
        je      e1k_poll
        push    r12
        push    r13
        push    r14
        xor     r14d, r14d              ; frames taken
        lea     rbp, [nic_dev]
        lea     r12, [rbp + VIO_Q]      ; queue 0's block
.next:
        mov     rsi, [r12 + Q_USED]
        movzx   eax, word [rsi + 2]
        cmp     eax, [r12 + Q_LAST_USED]
        je      .out
        lfence
        mov     edx, [r12 + Q_LAST_USED]
        and     edx, [r12 + Q_MASK]
        mov     r13d, [rsi + 4 + rdx*8]         ; the descriptor id = the buffer index
        mov     ecx, [rsi + 8 + rdx*8]          ; bytes written, header included
        inc     dword [r12 + Q_LAST_USED]
        and     dword [r12 + Q_LAST_USED], 0xFFFF
        inc     r14d
        cmp     r13d, NIC_RX_BUFS
        jae     .repost                 ; not ours - never happens, never trusted
        cmp     ecx, VNET_HDR_LEN + ETH_HDR
        jb      .repost                 ; too short to carry a type
        sub     ecx, VNET_HDR_LEN       ; ECX = the Ethernet frame length
        mov     eax, ecx
        add     [obs_page + OBS_BYTES_IN], rax
        mov     eax, r13d
        shl     eax, 11                 ; x NIC_RX_BUF
        lea     rsi, [nic_rx_bufs + VNET_HDR_LEN]
        add     rsi, rax                ; RSI = the Ethernet frame
        cmp     word [rsi + ETH_TYPE], ETHTYPE_ARP
        jne     .not_arp
        call    arp_input
        jmp     .repost
.not_arp:
        cmp     word [rsi + ETH_TYPE], ETHTYPE_IP
        jne     .repost
        call    ip_input
.repost:
        mov     rdi, [r12 + Q_AVAIL]    ; the buffer goes back: ring[idx & mask] = id
        movzx   ecx, word [rdi + 2]
        mov     edx, ecx
        and     edx, [r12 + Q_MASK]
        mov     [rdi + 4 + rdx*2], r13w
        mfence
        inc     ecx
        mov     [rdi + 2], cx
        mfence
        mov     rdx, [r12 + Q_DOORBELL]
        mov     word [rdx], 0
        jmp     .next
.out:
        mov     eax, r14d
        pop     r14
        pop     r13
        pop     r12
        ret

; ---------------------------------------------------------------------------
; The NIC the metal has - the e1000e driver (stage7/WIRE.md, ring 7b), per
; the 82574 datasheet, the register set the 82579LM shares. Chosen over the
; virtio-net above whenever both are present: nic_find dispatches on kind,
; and net_send / net_poll below dispatch on nic_kind. The function is owned
; before BAR0 is read; BAR0 is mapped uncached wherever the firmware put it;
; the device is reset with interrupts masked, so nothing a firmware driver
; left is trusted; the MAC is read from RAL0/RAH0; the link is awaited for
; ten seconds and its absence is a named error; then the two legacy rings.
; Only the BSP calls any of this, interrupts off, polled. Clobbers freely.
; ---------------------------------------------------------------------------

e1k_attach:
        mov     ebx, [e1k_bdf]
        mov     ecx, 0x04
        call    pci_cfg_read32
        and     eax, 0xFFFF             ; the status half is write-1-to-clear
        or      eax, PCI_CMD_MEMORY | PCI_CMD_MASTER | PCI_CMD_INTX_OFF
        call    pci_cfg_write32         ; owned BEFORE the BAR is read

        mov     ecx, 0x10               ; BAR0: a memory BAR, 32- or 64-bit
        call    pci_cfg_read32
        test    al, 1
        jnz     .bar_io
        mov     edx, eax
        and     eax, 0xFFFFFFF0
        mov     rdi, rax
        and     edx, 6
        cmp     edx, 4                  ; type 2 in bits 2:1 - a 64-bit BAR
        jne     .bar32
        mov     ecx, 0x14
        call    pci_cfg_read32
        shl     rax, 32
        or      rdi, rax
.bar32:
        mov     [e1k_bar], rdi
        mov     rax, rdi
        call    map_mmio_2m             ; the page holding its first byte
        lea     rax, [rdi + E1K_BAR_SIZE - 1]
        call    map_mmio_2m             ; and its last

        ; The reset: interrupts masked, CTRL.RST set, the reset write left
        ; alone for 25 ms, then CTRL awaited clear, interrupts masked again,
        ; ICR read once. Assume nothing about the state a firmware driver
        ; left. Every register write from here goes through e1k_write (item
        ; 19): the ME's window is checked BEFORE the write, so the no-access
        ; rule after the reset write is kept.
        mov     ecx, E1K_IMC
        mov     eax, 0xFFFFFFFF
        call    e1k_write
        mov     eax, [rdi + E1K_CTRL]
        or      eax, CTRL_RST
        mov     ecx, E1K_CTRL
        call    e1k_write
        ; No MMIO access for 25 ms: on the PCH's integrated LAN (82579LM) a
        ; read straight after the reset write hangs the processor - no fault,
        ; no timeout (ich8lan.c: "cannot issue a flush here because it hangs
        ; the hardware", then a 20 ms sleep). The twin's 82574L never shows
        ; it. Found on the HP's first watched boot, 17 September 2026.
        mov     ax, PIT_25MS
        call    pit_wait
        mov     r8d, E1K_RESET_TRIES
.reset_wait:
        mov     eax, [rdi + E1K_CTRL]
        test    eax, CTRL_RST
        jz      .reset_done
        mov     ax, PIT_200US
        call    pit_wait
        dec     r8d
        jnz     .reset_wait
        lea     rsi, [err_e1k_reset]
        call    serial_err
.reset_done:
        mov     ecx, E1K_IMC
        mov     eax, 0xFFFFFFFF
        call    e1k_write
        mov     eax, [rdi + E1K_ICR]

        ; The hardware bits (ring 7c item 18). The HP's fourth watched boot,
        ; 17 September 2026, ended "? ping" in the item 17 line: tdh 0 after
        ; tdt 1, sta 0x00, the link up, TXOFF clear, txdctl 0x00000000,
        ; tarc0 0x00000403 - the 82579LM never fetched the descriptor. Linux
        ; sets these bits on every init of the PCH's LAN before it transmits
        ; (e1000_initialize_hw_bits_ich8lan, ich8lan.c), read-modify-write,
        ; before the link is set up; the twin's 82574L fetches without them.
        ; The split follows Linux and the 82574 datasheet (the defines say
        ; which): the bits Linux writes on the 82574 too go to every e1000e,
        ; the bits reserved on the 82574 go to the PCH parts only.
        mov     eax, [rdi + E1K_CTRL_EXT]
        or      eax, CTRL_EXT_TXLS_FLOW
        mov     ecx, E1K_CTRL_EXT
        call    e1k_write
        mov     eax, [rdi + E1K_TXDCTL0]
        or      eax, TXDCTL_BIT22
        mov     ecx, E1K_TXDCTL0
        call    e1k_write
        mov     eax, [rdi + E1K_TXDCTL1]
        or      eax, TXDCTL_BIT22
        mov     ecx, E1K_TXDCTL1
        call    e1k_write
        ; One write per register, as Linux does it: a device that reads a
        ; reserved bit as 0 would lose it on a second read-modify-write.
        mov     edx, TARC0_COMMON
        cmp     dword [e1k_idx], 0
        je      .tarc0
        or      edx, TARC0_PCH
.tarc0: mov     eax, [rdi + E1K_TARC0]
        or      eax, edx
        mov     ecx, E1K_TARC0
        call    e1k_write               ; preserves EDX
        cmp     dword [e1k_idx], 0
        je      .hw_bits_done           ; the 82574L: nothing reserved written
        mov     eax, [rdi + E1K_TARC1]
        and     eax, ~TARC1_MULR_CLEAR
        or      eax, TARC1_PCH
        mov     ecx, E1K_TARC1
        call    e1k_write
.hw_bits_done:

        ; The MAC, from the receive address the firmware loaded from the
        ; EEPROM: RAL0 the first four bytes, RAH0's low half the last two,
        ; and RAH0.AV must say the address is valid. Then the nic line.
        mov     eax, [rdi + E1K_RAH0]
        test    eax, RAH_AV
        jz      .no_mac
        mov     [nic_mac + 4], ax
        mov     eax, [rdi + E1K_RAL0]
        mov     [nic_mac], eax
        lea     rsi, [msg_nic]
        call    serial_puts
        call    serial_putmac
        lea     rsi, [msg_crlf]
        call    serial_puts

        ; The link: SLU set, the forced speed and duplex, ILOS and PHY_RST
        ; cleared (the PHY autonegotiates; MDIC untouched this ring), then
        ; STATUS.LU awaited for ten seconds or a named error.
        mov     eax, [rdi + E1K_CTRL]
        and     eax, CTRL_LINK_KEEP
        or      eax, CTRL_SLU
        mov     ecx, E1K_CTRL
        call    e1k_write
        mov     r8d, E1K_LINK_TRIES
.link_wait:
        mov     eax, [rdi + E1K_STATUS]
        test    eax, STATUS_LU
        jnz     .link_up
        mov     ax, PIT_200US
        call    pit_wait
        dec     r8d
        jnz     .link_wait
        lea     rsi, [err_e1k_link]
        call    serial_err
.link_up:
        lea     rsi, [msg_link]
        call    serial_puts

        ; Receive: the multicast table zeroed, sixteen descriptors over the
        ; virtio driver's buffers (offset by the twelve-byte header), the
        ; ring's base, length, head and tail; legacy descriptors on one
        ; queue; RCTL enabled with broadcast accepted, 2048-byte buffers, the
        ; CRC stripped; then the tail moved to the last descriptor - the
        ; hardware owns 0..14 and stops at the tail.
        lea     rax, [e1k_rx_ring]
        mov     rdx, rax
        shr     rdx, 32
        jnz     .ring_high
        lea     rax, [e1k_tx_ring]
        mov     rdx, rax
        shr     rdx, 32
        jnz     .ring_high
        mov     ecx, E1K_MTA
.mta:   xor     eax, eax
        call    e1k_write
        add     ecx, 4
        cmp     ecx, E1K_MTA + 128 * 4
        jb      .mta
        lea     rsi, [e1k_rx_ring]
        lea     rdx, [nic_rx_bufs + VNET_HDR_LEN]
        xor     ecx, ecx
.rx_desc:
        mov     [rsi], rdx              ; the buffer's address
        mov     qword [rsi + 8], 0      ; length, checksum, status, errors, special: zero
        add     rsi, E1K_DESC
        add     rdx, NIC_RX_BUF
        inc     ecx
        cmp     ecx, E1K_RX_DESCS
        jb      .rx_desc
        ; The ring's base and length are read back after each write (item
        ; 19, e1k_verify): a register the ME's window swallowed is rewritten,
        ; and one that will not hold its value is a named error.
        lea     rax, [e1k_rx_ring]
        mov     ecx, E1K_RDBAL
        call    e1k_write
        call    e1k_verify
        shr     rax, 32
        mov     ecx, E1K_RDBAH
        call    e1k_write
        call    e1k_verify
        mov     eax, E1K_RX_DESCS * E1K_DESC
        mov     ecx, E1K_RDLEN
        call    e1k_write
        call    e1k_verify
        xor     eax, eax
        mov     ecx, E1K_RDH
        call    e1k_write
        mov     ecx, E1K_RDT
        call    e1k_write
        mov     eax, [rdi + E1K_RFCTL]
        and     eax, ~RFCTL_EXSTEN
        mov     ecx, E1K_RFCTL
        call    e1k_write
        xor     eax, eax
        mov     ecx, E1K_MRQC
        call    e1k_write
        mov     eax, RCTL_EN | RCTL_BAM | RCTL_SECRC
        mov     ecx, E1K_RCTL
        call    e1k_write
        mov     eax, E1K_RX_DESCS - 1
        mov     ecx, E1K_RDT
        call    e1k_write
        mov     dword [e1k_rx_head], 0

        ; Transmit: eight descriptors zeroed, the ring's base, length, head
        ; and tail, the inter-packet gap, TCTL enabled with the standard
        ; collision threshold and distance.
        push    rdi
        lea     rdi, [e1k_tx_ring]
        mov     ecx, E1K_TX_DESCS * E1K_DESC / 8
        xor     eax, eax
        rep     stosq
        pop     rdi
        lea     rax, [e1k_tx_ring]
        mov     ecx, E1K_TDBAL
        call    e1k_write
        call    e1k_verify
        shr     rax, 32
        mov     ecx, E1K_TDBAH
        call    e1k_write
        call    e1k_verify
        mov     eax, E1K_TX_DESCS * E1K_DESC
        mov     ecx, E1K_TDLEN
        call    e1k_write
        call    e1k_verify
        xor     eax, eax
        mov     ecx, E1K_TDH
        call    e1k_write
        mov     ecx, E1K_TDT
        call    e1k_write
        mov     eax, E1K_TIPG_COPPER
        mov     ecx, E1K_TIPG
        call    e1k_write
        ; TCTL is read, the fields we own masked, our bits ORed in, and
        ; written (ring 7c item 21) - never an absolute value. The 82579LM's
        ; reset default is 0x3003f0f8: it carries MULR (bit 28), and with
        ; MULR clear the PCH's MAC fetches descriptors and takes 16 bytes
        ; into the transmit FIFO but never commits a packet with EOP to the
        ; transmitter - no error, no counter, TDH 0, every register as
        ; written (the HP's seventh watched boot, through item 20's monitor).
        ; Every other bit keeps its reset default, as Linux's
        ; e1000_configure_tx leaves them; the twin's 82574L sends either way.
        mov     eax, [rdi + E1K_TCTL]
        and     eax, ~(TCTL_CT_FIELD | TCTL_COLD_FIELD)
        or      eax, TCTL_EN | TCTL_PSP | TCTL_CT | TCTL_COLD | TCTL_MULR
        mov     ecx, E1K_TCTL
        call    e1k_write
        mov     dword [e1k_tx_idx], 0
        ret
.bar_io:
        lea     rsi, [err_e1k_bar]
        call    serial_err
.no_mac:
        lea     rsi, [err_e1k_mac]
        call    serial_err
.ring_high:
        lea     rsi, [err_e1k_ring]
        call    serial_err

; e1k_send - the Ethernet frame is at nic_tx_buf + TX_BASE, ECX = its
; length (60 or more: net_send padded it and counted it). One legacy
; descriptor at e1k_tx_idx: the address, the length, EOP | IFCS | RS; the
; tail moved past it; its DD awaited - bounded, a dead device being an
; ERR:, not a hang. On the timeout, e1k_tx_state prints the device's state
; first (ring 7c item 17: the HP's 82579LM left the first frame's DD clear
; for five seconds on the second watched boot, 17 September 2026).
e1k_send:
        mov     rdi, [e1k_bar]
        call    e1k_arm                 ; RSI = the descriptor, the tail past it
        mov     r8d, VQ_POLL_TRIES
.poll:
        test    byte [rsi + TXD_STA], TXD_DD
        jnz     .done
        mov     ax, PIT_200US
        call    pit_wait
        dec     r8d
        jnz     .poll
        call    e1k_tx_state
        push    rsi
        lea     rsi, [err_nic_tx]
        call    serial_err_line         ; the named error on the chart, and no halt:
        pop     rsi
        jmp     e1k_monitor             ; the monitor (item 20); q halts as before
.done:
        ret

; e1k_arm - RDI = BAR, ECX = the frame's length. The legacy descriptor at
; e1k_tx_idx filled for the frame at nic_tx_buf + TX_BASE, the index
; advanced, the tail moved past it through e1k_write. Returns RSI = the
; descriptor. e1k_send's arming, on its own so the monitor's t command
; re-arms exactly as a send does (item 20).
e1k_arm:
        mov     eax, [e1k_tx_idx]
        shl     eax, 4                  ; x E1K_DESC
        lea     rsi, [e1k_tx_ring]
        add     rsi, rax                ; RSI = this send's descriptor
        lea     rax, [nic_tx_buf + TX_BASE]
        mov     [rsi], rax              ; the frame's address
        mov     [rsi + TXD_LEN], cx
        mov     byte [rsi + 10], 0      ; CSO: no checksum offload
        mov     byte [rsi + TXD_CMD], TXD_EOP | TXD_IFCS | TXD_RS
        mov     byte [rsi + TXD_STA], 0
        mov     byte [rsi + 13], 0      ; CSS
        mov     word [rsi + 14], 0      ; special
        sfence
        mov     eax, [e1k_tx_idx]
        inc     eax
        and     eax, E1K_TX_DESCS - 1
        mov     [e1k_tx_idx], eax
        mov     ecx, E1K_TDT
        call    e1k_write               ; the tail past the descriptor: sent
        ret

; e1k_tx_state - RDI = BAR, RSI = the descriptor that timed out. One line on
; serial (and, through the tee, on the glass) naming the device's state, so
; the next boot on the metal says which half the defect is in:
;
;   e1k: tdh N tdt N status 0x… ctrl 0x… tctl 0x… txdctl 0x… tarc0 0x…
;        ctrlext 0x… fwsm 0x… sta 0x… ring 0x…
;
; How to read it: tdh still 0 - the descriptor was never fetched, which
; points at the PCH LAN's descriptor-fetch setup (the TXDCTL and TARC bits
; Linux sets in e1000_initialize_hw_bits_ich8lan before it transmits); tdh
; at 1 - the frame went out and only the DD write-back is missing; status
; bit 4 (TXOFF) set - transmit is paused by flow control; fwsm says whether
; the ME holds the interface; sta is the descriptor's own status byte, ring
; the transmit ring's physical address (identity-mapped, so the label's
; address is the bus address the device was given). A failure path no green
; run takes: no S7: line, no frozen counter moved. Preserves RSI. The
; fields are e1k_tx_fields, shared with the monitor's d command (item 20).
e1k_tx_state:
        push    rsi
        push    rbx
        mov     rbx, rsi
        lea     rsi, [msg_e1k_prefix]
        call    serial_puts
        call    e1k_tx_fields
        lea     rsi, [msg_crlf]
        call    serial_puts
        pop     rbx
        pop     rsi
        ret

; e1k_tx_fields - RDI = BAR, RBX = the descriptor. The e1k: line's fields,
; "tdh N ... expect 0x...", no prefix and no line end. Preserves RSI.
e1k_tx_fields:
        push    rsi
        lea     rsi, [msg_tdh]
        call    serial_puts
        mov     eax, [rdi + E1K_TDH]
        call    serial_putdec
        lea     rsi, [msg_e1k_tdt]
        call    serial_puts
        mov     eax, [rdi + E1K_TDT]
        call    serial_putdec
        lea     rsi, [msg_e1k_status]
        call    serial_puts
        mov     eax, [rdi + E1K_STATUS]
        call    serial_puthex32
        lea     rsi, [msg_e1k_ctrl]
        call    serial_puts
        mov     eax, [rdi + E1K_CTRL]
        call    serial_puthex32
        lea     rsi, [msg_e1k_tctl]
        call    serial_puts
        mov     eax, [rdi + E1K_TCTL]
        call    serial_puthex32
        lea     rsi, [msg_e1k_txdctl]
        call    serial_puts
        mov     eax, [rdi + E1K_TXDCTL0]
        call    serial_puthex32
        lea     rsi, [msg_e1k_tarc0]
        call    serial_puts
        mov     eax, [rdi + E1K_TARC0]
        call    serial_puthex32
        lea     rsi, [msg_e1k_ctrlext]
        call    serial_puts
        mov     eax, [rdi + E1K_CTRL_EXT]
        call    serial_puthex32
        lea     rsi, [msg_e1k_fwsm]
        call    serial_puts
        mov     eax, [rdi + E1K_FWSM]
        call    serial_puthex32
        lea     rsi, [msg_e1k_sta]
        call    serial_puts
        mov     al, [rbx + TXD_STA]
        call    serial_puthex8
        lea     rsi, [msg_e1k_tdlen]
        call    serial_puts
        mov     eax, [rdi + E1K_TDLEN]
        call    serial_putdec
        lea     rsi, [msg_e1k_tdbal]
        call    serial_puts
        mov     eax, [rdi + E1K_TDBAL]
        call    serial_puthex32
        lea     rsi, [msg_e1k_tdbah]
        call    serial_puts
        mov     eax, [rdi + E1K_TDBAH]
        call    serial_puthex32
        lea     rsi, [msg_e1k_expect]
        call    serial_puts
        lea     rax, [e1k_tx_ring]
        call    serial_puthex64
        pop     rsi
        ret

; e1k_write - RDI = BAR, ECX = register offset, EAX = the value. Waits for
; FWSM.PCIM2PCI (bit 24) to clear - the ME's own access to the MAC's
; registers, during which a host write can be lost (Linux's __ew32_prepare
; under FLAG2_PCIM2PCI_ARBITER_WA: the 82579 with FW_VALID set, the HP
; exactly; ring 7c item 19) - bounded as Linux bounds it (2000 x 50 us),
; then writes; when the bound runs out it writes anyway, as Linux does. On
; the twin's 82574L FWSM reads 0 and the first read takes the clear path.
; Preserves every register.
e1k_write:
        push    rax
        push    rdx
        mov     edx, E1K_PCIM2PCI_TRIES
.wait:  test    dword [rdi + E1K_FWSM], FWSM_PCIM2PCI
        jz      .go
        mov     ax, PIT_50US
        call    pit_wait
        dec     edx
        jnz     .wait
.go:    pop     rdx
        pop     rax
        mov     [rdi + rcx], eax
        ret

; e1k_verify - RDI = BAR, ECX = offset, EAX = the value just written. Reads
; the register back; on a mismatch rewrites it (through the wait), at most
; E1K_HOLD_TRIES times, then the named error with the offset, the value
; and what the device holds. Preserves every register.
e1k_verify:
        push    rdx
        mov     edx, E1K_HOLD_TRIES
.check: cmp     eax, [rdi + rcx]
        je      .ok
        call    e1k_write
        dec     edx
        jnz     .check
        pop     rdx
        jmp     e1k_hold_err
.ok:    pop     rdx
        ret

; e1k_hold_err - RDI = BAR, ECX = offset, EAX = the value that would not
; hold. One ERR: line naming the register, the value written and the value
; read, then the halt - serial_err's shape with three numbers in it.
e1k_hold_err:
        mov     ebx, eax
        lea     rsi, [msg_err]
        call    serial_puts
        lea     rsi, [msg_e1k_hold]
        call    serial_puts
        mov     eax, ecx
        call    serial_puthex32
        lea     rsi, [msg_e1k_wrote]
        call    serial_puts
        mov     eax, ebx
        call    serial_puthex32
        lea     rsi, [msg_e1k_read]
        call    serial_puts
        mov     eax, [rdi + rcx]
        call    serial_puthex32
        lea     rsi, [msg_e1k_hold_tail]
        call    serial_puts
        lea     rsi, [msg_crlf]
        call    serial_puts
        jmp     halt_forever

; ---------------------------------------------------------------------------
; The serial monitor (ring 7c item 20) - the umbilical for the metal's
; debugging. Entered only on the transmit timeout, after the e1k: line and
; the named error, so no green run ever reaches it: no S7: line, no frozen
; counter moved. Items 16 to 19 each cost the owner a flash and a boot for
; one question; from here the questions go over the serial line, many per
; boot. Commands are one line each, read from COM1 by polling LSR bit 0;
; every answer is one line starting "mon: ", through the tee (on the chart
; and on the glass, as the e1k: line is). Hex arguments, no prefix.
;
;   r OFF      the dword at BAR0 + OFF          mon: r 00000400 0003f0fa
;   w OFF VAL  e1k_write, then read back        mon: w 00003820 00001234 read 00001234
;   d          the e1k: line's fields and more  mon: tdh 0 tdt 1 ... gcr 0x...
;   t          the frame re-armed in the next   mon: t tdh 2 tdt 2 sta 0x01
;              descriptor as e1k_send arms it,
;              TDT moved, 100 ms, then the head
;   m ADDR     16 bytes of memory               mon: m 00000000004ce000 00 f0 ...
;   q          leave: the halt                  mon: bye
;   anything else                               mon: ?
;
; OFF must be below the BAR's size and dword aligned; ADDR at most
; 0xFFFFFFF0 (the identity map); VAL 32 bits. A w to CTRL with RST set
; waits 25 ms before its read-back - item 16's rule, so a reset typed
; through the monitor cannot hang the PCH's LAN. Every wait inside a
; command is bounded; the wait for the next line is the human's. RDI = BAR
; throughout; RSI = the descriptor that timed out on entry.
; ---------------------------------------------------------------------------
e1k_monitor:
        mov     [mon_txd], rsi
        lea     rsi, [msg_mon_ready]
        call    serial_puts
.eol:   lea     rsi, [msg_crlf]
        call    serial_puts
.loop:
        call    mon_getline
        lea     rsi, [mon_line]
        mov     al, [rsi]
        inc     rsi                     ; RSI at the first argument, or the NUL
        cmp     al, 'r'
        je      .read
        cmp     al, 'w'
        je      .write
        cmp     al, 'd'
        je      .dump
        cmp     al, 't'
        je      .tx
        cmp     al, 'm'
        je      .mem
        cmp     al, 'q'
        je      .quit
.unknown:
        lea     rsi, [msg_mon_what]
        call    serial_puts
        jmp     .eol

.read:
        call    mon_reg                 ; RAX = OFF, in range and aligned
        jc      .unknown
        mov     ecx, eax
        lea     rsi, [msg_mon_r]
        call    serial_puts
        call    serial_puthex32
        mov     al, ' '
        call    serial_putc
        mov     eax, [rdi + rcx]
        call    serial_puthex32
        jmp     .eol

.write:
        call    mon_reg
        jc      .unknown
        mov     ecx, eax
        call    mon_hex                 ; RAX = VAL
        jc      .unknown
        mov     rdx, rax
        shr     rdx, 32
        jnz     .unknown                ; a register is 32 bits
        call    e1k_write               ; the ME's window awaited, then the write
        test    ecx, ecx
        jnz     .w_back
        test    eax, CTRL_RST
        jz      .w_back
        push    rax                     ; CTRL.RST: no access for 25 ms (item 16)
        mov     ax, PIT_25MS
        call    pit_wait
        pop     rax
.w_back:
        lea     rsi, [msg_mon_w]
        call    serial_puts
        push    rax
        mov     eax, ecx
        call    serial_puthex32
        mov     al, ' '
        call    serial_putc
        pop     rax
        call    serial_puthex32
        lea     rsi, [msg_mon_read]
        call    serial_puts
        mov     eax, [rdi + rcx]
        call    serial_puthex32
        jmp     .eol

.dump:
        lea     rsi, [msg_mon]
        call    serial_puts
        push    rbx
        mov     rbx, [mon_txd]
        call    e1k_tx_fields
        pop     rbx
        ; The rest from a table whose names sit inline beside their offsets
        ; (never a table of label addresses: those are RVAs): dw offset,
        ; db kind (0 hex, 1 decimal), the name, 0; dw 0xFFFF ends it.
        lea     rsi, [mon_d_table]
.d_next:
        movzx   ecx, word [rsi]
        cmp     ecx, 0xFFFF
        je      .eol
        movzx   edx, byte [rsi + 2]
        add     rsi, 3
        call    serial_puts             ; the name; RSI preserved
.d_skip:
        lodsb
        test    al, al
        jnz     .d_skip                 ; RSI past the NUL
        mov     eax, [rdi + rcx]
        test    edx, edx
        jnz     .d_dec
        call    serial_puthex32
        jmp     .d_next
.d_dec: call    serial_putdec
        jmp     .d_next

.tx:
        mov     rsi, [mon_txd]
        movzx   ecx, word [rsi + TXD_LEN]       ; the same frame, still in nic_tx_buf
        call    e1k_arm                 ; RSI = the next descriptor, the tail past it
        mov     ecx, 10
.t_wait:
        mov     ax, PIT_10MS
        call    pit_wait
        dec     ecx
        jnz     .t_wait                 ; 100 ms
        push    rsi
        lea     rsi, [msg_mon_t]
        call    serial_puts
        mov     eax, [rdi + E1K_TDH]
        call    serial_putdec
        lea     rsi, [msg_e1k_tdt]
        call    serial_puts
        mov     eax, [rdi + E1K_TDT]
        call    serial_putdec
        lea     rsi, [msg_e1k_sta]
        call    serial_puts
        pop     rsi
        mov     al, [rsi + TXD_STA]
        call    serial_puthex8
        jmp     .eol

.mem:
        call    mon_hex                 ; RAX = ADDR
        jc      .unknown
        mov     rdx, 0xFFFFFFF0
        cmp     rax, rdx
        ja      .unknown                ; beyond the identity map
        lea     rsi, [msg_mon_m]
        call    serial_puts
        call    serial_puthex64
        mov     rsi, rax
        mov     ecx, 16
.m_byte:
        mov     al, ' '
        call    serial_putc
        lodsb
        call    serial_puthex8
        dec     ecx
        jnz     .m_byte
        jmp     .eol

.quit:
        lea     rsi, [msg_mon_bye]
        call    serial_puts
        lea     rsi, [msg_crlf]
        call    serial_puts
        jmp     halt_forever

; mon_getline - one line from COM1 into mon_line, NUL-terminated: LSR bit 0
; polled, RBR read; CR ignored, LF ends the line, bytes past the buffer
; dropped. Preserves everything.
mon_getline:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        lea     rbx, [mon_line]
        xor     ecx, ecx
.byte:  mov     dx, COM1_LSR
        in      al, dx
        test    al, 1                   ; data ready?
        jz      .byte
        mov     dx, COM1
        in      al, dx
        cmp     al, 13
        je      .byte
        cmp     al, 10
        je      .done
        cmp     ecx, MON_LINE_MAX - 1
        jae     .byte
        mov     [rbx + rcx], al
        inc     ecx
        jmp     .byte
.done:  mov     byte [rbx + rcx], 0
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret

; mon_hex - RSI at a hex field (leading spaces skipped): up to 16 digits,
; 0-9 a-f A-F, ended by a space or the NUL. Returns RAX and RSI past the
; field, or CF set on no digit, a bad character or too many digits.
mon_hex:
        push    rcx
        push    rdx
        xor     eax, eax
        xor     ecx, ecx                ; digits taken
.skip:  cmp     byte [rsi], ' '
        jne     .digit
        inc     rsi
        jmp     .skip
.digit: movzx   edx, byte [rsi]
        cmp     dl, '0'
        jb      .end
        cmp     dl, '9'
        jbe     .dec
        or      dl, 0x20                ; A-F as a-f
        cmp     dl, 'a'
        jb      .bad
        cmp     dl, 'f'
        ja      .bad
        sub     dl, 'a' - 10
        jmp     .take
.dec:   sub     dl, '0'
.take:  cmp     ecx, 16
        jae     .bad
        shl     rax, 4
        or      rax, rdx
        inc     ecx
        inc     rsi
        jmp     .digit
.end:   cmp     byte [rsi], 0
        je      .term
        cmp     byte [rsi], ' '
        jne     .bad
.term:  test    ecx, ecx
        jz      .bad
        clc
        jmp     .out
.bad:   stc
.out:   pop     rdx
        pop     rcx
        ret

; mon_reg - mon_hex, then the register rule: below the BAR's size and
; dword aligned. CF set otherwise.
mon_reg:
        call    mon_hex
        jc      .out
        cmp     rax, E1K_BAR_SIZE
        jae     .bad
        test    al, 3
        jnz     .bad
        clc
        ret
.bad:   stc
.out:   ret

; e1k_poll - every frame the device has delivered since the last look,
; dispatched by EtherType and its descriptor handed back. Returns EAX = the
; number of frames taken; preserves R12-R14 as the virtio path does.
e1k_poll:
        push    r12
        push    r13
        push    r14
        xor     r14d, r14d              ; frames taken
        mov     r12, [e1k_bar]
.next:
        mov     r13d, [e1k_rx_head]
        mov     eax, r13d
        shl     eax, 4                  ; x E1K_DESC
        lea     rsi, [e1k_rx_ring]
        add     rsi, rax                ; RSI = the head descriptor
        test    byte [rsi + RXD_STATUS], RXD_DD
        jz      .out
        lfence
        inc     r14d
        movzx   ecx, word [rsi + RXD_LEN]       ; ECX = the frame's length, CRC stripped
        cmp     byte [rsi + RXD_ERRORS], 0
        jne     .recycle                ; A4: an errored frame is recycled unread
        test    byte [rsi + RXD_STATUS], RXD_EOP
        jz      .recycle                ; a frame that did not fit one buffer: dropped
        cmp     ecx, ETH_HDR
        jb      .recycle                ; too short to carry a type
        mov     eax, ecx
        add     [obs_page + OBS_BYTES_IN], rax
        mov     eax, r13d
        shl     eax, 11                 ; x NIC_RX_BUF
        lea     rsi, [nic_rx_bufs + VNET_HDR_LEN]
        add     rsi, rax                ; RSI = the Ethernet frame
        cmp     word [rsi + ETH_TYPE], ETHTYPE_ARP
        jne     .not_arp
        call    arp_input
        jmp     .recycle
.not_arp:
        cmp     word [rsi + ETH_TYPE], ETHTYPE_IP
        jne     .recycle
        call    ip_input
.recycle:
        mov     eax, r13d
        shl     eax, 4
        lea     rsi, [e1k_rx_ring]
        add     rsi, rax
        mov     qword [rsi + 8], 0      ; length, status and errors cleared: ours again
        sfence
        mov     rdi, r12                ; RDI is dead here; RSI is recomputed above
        mov     ecx, E1K_RDT
        mov     eax, r13d
        call    e1k_write               ; this descriptor back to the hardware
        inc     r13d
        and     r13d, E1K_RX_DESCS - 1
        mov     [e1k_rx_head], r13d
        jmp     .next
.out:
        mov     eax, r14d
        pop     r14
        pop     r13
        pop     r12
        ret

; csum_add - RSI = bytes, ECX = how many, EAX = the running sum in. Returns
; EAX = the running sum out: 16-bit words in memory order added into a
; 32-bit accumulator, an odd trailing byte as the low byte of a final word.
; Byte order does not matter to a one's complement sum as long as the
; result is stored the same way, which csum_fold's caller does. Preserves
; everything but EAX.
csum_add:
        push    rcx
        push    rdx
        push    rsi
.words:
        cmp     ecx, 2
        jb      .odd
        movzx   edx, word [rsi]
        add     eax, edx
        add     rsi, 2
        sub     ecx, 2
        jmp     .words
.odd:
        test    ecx, ecx
        jz      .done
        movzx   edx, byte [rsi]
        add     eax, edx
.done:
        pop     rsi
        pop     rdx
        pop     rcx
        ret

; csum_fold - EAX = a running sum. Returns AX = its one's complement, the
; value to store in a checksum field; a verified header sums to 0xFFFF
; before the complement, so a verifier checks for AX == 0 after it.
csum_fold:
        push    rdx
        mov     edx, eax
        shr     edx, 16
        and     eax, 0xFFFF
        add     eax, edx
        mov     edx, eax
        shr     edx, 16
        and     eax, 0xFFFF
        add     eax, edx                ; two folds cover any 32-bit sum
        not     eax
        and     eax, 0xFFFF
        pop     rdx
        ret

; arp_input - RSI = an Ethernet frame carrying ARP, ECX = its length. A
; request for our address is answered; a reply from the broker's address
; caches its MAC. Anything else is dropped.
arp_input:
        cmp     ecx, ARP_LEN
        jb      .drop
        cmp     word [rsi + ARP_HTYPE], 0x0100  ; Ethernet
        jne     .drop
        cmp     word [rsi + ARP_PTYPE], ETHTYPE_IP
        jne     .drop
        cmp     byte [rsi + ARP_HLEN], 6
        jne     .drop
        cmp     byte [rsi + ARP_PLEN], 4
        jne     .drop
        cmp     word [rsi + ARP_OPER], ARP_OP_REPLY
        je      .reply
        cmp     word [rsi + ARP_OPER], ARP_OP_REQUEST
        jne     .drop
        cmp     dword [rsi + ARP_TPA], OUR_IP
        jne     .drop

        ; A request for us: the reply, built from the request.
        lea     rdi, [nic_tx_buf + TX_BASE]
        push    rsi
        lea     rsi, [rsi + ETH_SRC]            ; to the asker
        movsd
        movsw
        pop     rsi
        push    rsi
        lea     rsi, [nic_mac]                  ; from us
        movsd
        movsw
        pop     rsi
        mov     word [rdi], ETHTYPE_ARP
        mov     word [rdi + 2], 0x0100
        mov     word [rdi + 4], ETHTYPE_IP
        mov     byte [rdi + 6], 6
        mov     byte [rdi + 7], 4
        mov     word [rdi + 8], ARP_OP_REPLY
        add     rdi, 10                         ; sender: our MAC, our IP
        push    rsi
        lea     rsi, [nic_mac]
        movsd
        movsw
        pop     rsi
        mov     dword [rdi], OUR_IP
        add     rdi, 4
        push    rsi
        lea     rsi, [rsi + ARP_SHA]            ; target: the asker's MAC and IP
        movsd
        movsw
        movsd
        pop     rsi
        mov     ecx, ARP_LEN
        call    net_send
        ret
.reply:
        cmp     dword [rsi + ARP_SPA], BROKER_IP
        jne     .drop
        lea     rdi, [broker_mac]
        add     rsi, ARP_SHA
        movsd
        movsw
        mov     dword [broker_mac_ok], 1
.drop:
        ret

; arp_resolve - the broker's MAC into broker_mac, from the cache or by
; asking: a broadcast request, then up to a second of polling, three tries.
; Returns EAX = 1 with the MAC known, or 0. Nothing here halts.
arp_resolve:
        cmp     dword [broker_mac_ok], 0
        jne     .known
        mov     r15d, ARP_TRIES
.try:
        lea     rdi, [nic_tx_buf + TX_BASE]
        mov     eax, -1
        stosd                                   ; broadcast
        stosw
        lea     rsi, [nic_mac]
        movsd
        movsw
        mov     word [rdi], ETHTYPE_ARP
        mov     word [rdi + 2], 0x0100
        mov     word [rdi + 4], ETHTYPE_IP
        mov     byte [rdi + 6], 6
        mov     byte [rdi + 7], 4
        mov     word [rdi + 8], ARP_OP_REQUEST
        add     rdi, 10
        lea     rsi, [nic_mac]                  ; sender: us
        movsd
        movsw
        mov     dword [rdi], OUR_IP
        xor     eax, eax                        ; target MAC unknown
        mov     [rdi + 4], eax
        mov     [rdi + 8], ax
        mov     dword [rdi + 10], BROKER_IP
        mov     ecx, ARP_LEN
        call    net_send

        mov     r14d, ARP_WAIT_TICKS
.wait:
        call    net_poll
        cmp     dword [broker_mac_ok], 0
        jne     .known
        mov     ax, PIT_200US
        call    pit_wait
        dec     r14d
        jnz     .wait
        dec     r15d
        jnz     .try
        xor     eax, eax
        ret
.known:
        mov     eax, 1
        ret

; ip_input - RSI = an Ethernet frame carrying IPv4, ECX = its length. Plain
; 20-byte headers only, addressed to us, unfragmented, checksum verified,
; protocol TCP - anything else is dropped without a word. Hands tcp_input
; RSI = the frame, ECX = the frame length, EDX = the IPv4 payload length.
ip_input:
        cmp     ecx, ETH_HDR + IP_HDR
        jb      .drop
        cmp     byte [rsi + IP_VER], 0x45       ; IPv4, no options
        jne     .drop
        cmp     dword [rsi + IP_DST], OUR_IP
        jne     .drop
        mov     ax, [rsi + IP_FRAG]
        and     ax, 0xFF3F                      ; MF and the fragment offset (memory order)
        jnz     .drop
        cmp     byte [rsi + IP_PROTO], IP_PROTO_TCP
        jne     .drop
        movzx   edx, word [rsi + IP_TOTLEN]
        xchg    dl, dh                          ; total length, host order
        cmp     edx, IP_HDR
        jb      .drop
        lea     eax, [rdx + ETH_HDR]
        cmp     eax, ecx
        ja      .drop                           ; claims more than arrived
        push    rcx
        push    rdx
        push    rsi
        add     rsi, ETH_HDR
        mov     ecx, IP_HDR
        xor     eax, eax
        call    csum_add
        call    csum_fold
        pop     rsi
        pop     rdx
        pop     rcx
        test    ax, ax
        jnz     .drop                           ; a bad header checksum is silence
        sub     edx, IP_HDR                     ; EDX = the payload length
        call    tcp_input
.drop:
        ret

; ip_send - the payload is already at nic_tx_buf + TX_PAYLOAD; ECX = its
; length, DL = the protocol. Builds the Ethernet and IPv4 headers to the
; broker (its MAC must be known), computes the header checksum, sends.
ip_send:
        push    rcx
        push    rdx
        lea     rdi, [nic_tx_buf + TX_BASE]
        lea     rsi, [broker_mac]
        movsd
        movsw
        lea     rsi, [nic_mac]
        movsd
        movsw
        mov     word [rdi], ETHTYPE_IP
        pop     rdx
        pop     rcx
        lea     rdi, [nic_tx_buf + TX_IP]
        mov     byte [rdi + 0], 0x45
        mov     byte [rdi + 1], 0
        lea     eax, [rcx + IP_HDR]
        xchg    al, ah
        mov     [rdi + 2], ax                   ; total length, big endian
        mov     ax, [ip_ident]
        inc     word [ip_ident]
        xchg    al, ah
        mov     [rdi + 4], ax
        mov     word [rdi + 6], 0x0040          ; DF, offset 0 (40 00 in memory)
        mov     byte [rdi + 8], 64              ; TTL
        mov     [rdi + 9], dl
        mov     word [rdi + 10], 0
        mov     dword [rdi + 12], OUR_IP
        mov     dword [rdi + 16], BROKER_IP
        push    rcx
        mov     rsi, rdi
        mov     ecx, IP_HDR
        xor     eax, eax
        call    csum_add
        call    csum_fold
        mov     [rdi + 10], ax
        pop     rcx
        add     ecx, ETH_HDR + IP_HDR
        call    net_send
        ret

; ---------------------------------------------------------------------------
; TCP, client-only (plan decisions 4, 5 and 6): one connection at a time,
; one segment in flight, in-order delivery only, immediate ACKs, MSS 1460
; offered, a 4096-byte window, the guest the active closer, a RST honoured
; from any state. Timers count PIT breaths of 200 us. Nothing here halts:
; every failure is a verdict umbilical_ask turns into "no answer from the
; broker". The connection block is tcb (the TCB_* offsets below); the
; response is assembled by its length prefix into rx_stream. Only the BSP
; calls any of this.
; ---------------------------------------------------------------------------

%define TCB_STATE           0           ; u32  one of TS_*
%define TCB_LPORT           4           ; u32  our port, host order
%define TCB_ISS             8           ; u32  our initial sequence number
%define TCB_SND_NXT         12          ; u32  next sequence number to send
%define TCB_SND_UNA         16          ; u32  oldest unacknowledged
%define TCB_RCV_NXT         20          ; u32  next sequence number expected
%define TCB_PEER_FIN        24          ; u32  the peer has finished sending
%define TCB_PEER_RST        28          ; u32  the peer reset the connection
%define TCB_SIZE            32

%define TS_CLOSED           0
%define TS_SYN_SENT         1
%define TS_ESTABLISHED      2
%define TS_FIN_SENT         3

%define TCP_SPORT           0           ; offsets inside a TCP header
%define TCP_DPORT           2
%define TCP_SEQ             4
%define TCP_ACK             8
%define TCP_DOFF            12
%define TCP_FLAGS           13
%define TCP_WINDOW          14
%define TCP_CSUM            16
%define TCP_URG             18
%define TCP_HDR             20

%define TF_FIN              0x01
%define TF_SYN              0x02
%define TF_RST              0x04
%define TF_PSH              0x08
%define TF_ACK              0x10

%define BROKER_PORT         9999
%define BROKER_PORT_BE      0x0F27      ; 27 0F in memory order
%define FIRST_PORT          49152
%define TCP_WINDOW_BYTES    4096
%define TCP_MSS_OPTION      0xB4050402  ; 02 04 05 B4 in memory order

%define TICKS_PER_SECOND    5000        ; 200 us breaths
%define SYN_TRIES           5
%define DATA_TRIES          5
%define RESPONSE_TICKS      750000      ; 150 s, a question (UMBILICAL.md)
%define GROW_TICKS          3000000     ; 600 s, a request (GERMLINE.md)
%define QUESTION_MAX        498         ; a question's body, bytes
%define REQUEST_BODY_MAX    497         ; a request's body: the marker takes one
%define CLOSE_TICKS         5000        ; a second, then we stop caring

%define RX_STREAM_MAX       (4 + RESPONSE_MAX)
%define RESPONSE_MAX        4096
%define REQUEST_MAX         498

; net_breathe - one 200 us breath of a wait loop: poll the wire, and give
; the working indicator its tick. Preserves everything.
net_breathe:
        call    molt_breath             ; ring 8a: the heartbeat, the pet (A1)
        push    rax
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    rbp
        push    r8
        push    r9
        push    r10
        push    r11
        call    net_poll
        test    eax, eax
        jnz     .polled                 ; something arrived: no nap this breath
        mov     ax, PIT_200US
        call    pit_wait
.polled:
        call    spinner_tick
        pop     r11
        pop     r10
        pop     r9
        pop     r8
        pop     rbp
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rax
        ret

; tcp_checksum - RSI = a TCP segment (header and payload), ECX = its length,
; EDX = the peer's IP as it sits in memory. Returns AX = the checksum with
; the pseudo-header folded in. Preserves everything else.
tcp_checksum:
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        lea     rdi, [pseudo_hdr]
        mov     dword [rdi], OUR_IP             ; source, then destination -
        mov     [rdi + 4], edx                  ; order does not change a sum
        mov     byte [rdi + 8], 0
        mov     byte [rdi + 9], IP_PROTO_TCP
        mov     eax, ecx
        xchg    al, ah
        mov     [rdi + 10], ax                  ; TCP length, big endian
        push    rsi
        push    rcx
        mov     rsi, rdi
        mov     ecx, 12
        xor     eax, eax
        call    csum_add
        pop     rcx
        pop     rsi
        call    csum_add
        call    csum_fold
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        ret

; tcp_output - AL = flags, ECX = payload length (the payload already sits at
; nic_tx_buf + TX_PAYLOAD + TCP_HDR, or + TCP_HDR + 4 when AL has SYN, which
; carries the MSS option), EBX = the sequence number to send. Builds the
; header with the current acknowledgement and window, checksums with the
; pseudo-header, and hands it to ip_send.
tcp_output:
        push    rax
        lea     rdi, [nic_tx_buf + TX_PAYLOAD]
        mov     edx, [tcb + TCB_LPORT]
        xchg    dl, dh
        mov     [rdi + TCP_SPORT], dx
        mov     word [rdi + TCP_DPORT], BROKER_PORT_BE
        mov     edx, ebx
        bswap   edx
        mov     [rdi + TCP_SEQ], edx
        mov     edx, [tcb + TCB_RCV_NXT]
        bswap   edx
        mov     [rdi + TCP_ACK], edx
        mov     edx, 5                          ; header words
        test    al, TF_SYN
        jz      .no_option
        mov     edx, 6
        mov     dword [rdi + TCP_HDR], TCP_MSS_OPTION
.no_option:
        shl     dl, 4
        mov     [rdi + TCP_DOFF], dl
        mov     [rdi + TCP_FLAGS], al
        mov     word [rdi + TCP_WINDOW], (TCP_WINDOW_BYTES >> 8) | ((TCP_WINDOW_BYTES & 0xFF) << 8)
        mov     word [rdi + TCP_CSUM], 0
        mov     word [rdi + TCP_URG], 0
        shr     dl, 4
        movzx   edx, dl
        shl     edx, 2                          ; header bytes
        add     ecx, edx                        ; ECX = the segment length
        mov     rsi, rdi
        mov     edx, BROKER_IP
        call    tcp_checksum
        mov     [rdi + TCP_CSUM], ax
        mov     dl, IP_PROTO_TCP
        call    ip_send
        pop     rax
        ret

; tcp_input - RSI = an Ethernet frame carrying IPv4/TCP, ECX = the frame
; length, EDX = the IPv4 payload length. Ours only (the broker's port to our
; port), checksum verified with the pseudo-header, then the state machine:
; RST from any state; SYN-ACK while connecting; in-order data and FIN while
; established, acknowledged at once; the ACK of our FIN. Must preserve
; R12-R14 (net_poll's loop) - it uses none of them.
tcp_input:
        cmp     edx, TCP_HDR
        jb      .drop
        cmp     dword [tcb + TCB_STATE], TS_CLOSED
        je      .drop
        cmp     dword [rsi + IP_SRC], BROKER_IP
        jne     .drop
        lea     rdi, [rsi + ETH_HDR + IP_HDR]   ; RDI = the TCP header
        cmp     word [rdi + TCP_SPORT], BROKER_PORT_BE
        jne     .drop
        movzx   eax, word [rdi + TCP_DPORT]
        xchg    al, ah
        cmp     eax, [tcb + TCB_LPORT]
        jne     .drop

        push    rsi
        push    rcx
        mov     rsi, rdi
        mov     ecx, edx
        push    rdx
        mov     edx, BROKER_IP
        call    tcp_checksum
        pop     rdx
        pop     rcx
        pop     rsi
        test    ax, ax
        jnz     .drop                           ; a bad checksum is silence

        movzx   ecx, byte [rdi + TCP_DOFF]
        shr     ecx, 4
        shl     ecx, 2                          ; ECX = header bytes
        cmp     ecx, TCP_HDR
        jb      .drop
        cmp     ecx, edx
        ja      .drop
        sub     edx, ecx                        ; EDX = payload bytes
        lea     r8, [rdi + rcx]                 ; R8 = the payload
        movzx   r9d, byte [rdi + TCP_FLAGS]
        mov     r10d, [rdi + TCP_SEQ]
        bswap   r10d                            ; R10D = seq
        mov     r11d, [rdi + TCP_ACK]
        bswap   r11d                            ; R11D = ack

        test    r9d, TF_RST
        jz      .not_rst
        mov     dword [tcb + TCB_PEER_RST], 1
        mov     dword [tcb + TCB_STATE], TS_CLOSED
        ret
.not_rst:
        cmp     dword [tcb + TCB_STATE], TS_SYN_SENT
        jne     .open
        and     r9d, TF_SYN | TF_ACK
        cmp     r9d, TF_SYN | TF_ACK
        jne     .drop
        cmp     r11d, [tcb + TCB_SND_NXT]       ; must acknowledge our SYN
        jne     .drop
        lea     eax, [r10 + 1]
        mov     [tcb + TCB_RCV_NXT], eax
        mov     [tcb + TCB_SND_UNA], r11d
        mov     dword [tcb + TCB_STATE], TS_ESTABLISHED
        jmp     .ack

.open:
        test    r9d, TF_ACK
        jz      .no_ack
        ; Accept an acknowledgement that lies within what is outstanding:
        ; snd_una < ack <= snd_nxt, in modular arithmetic.
        mov     eax, r11d
        sub     eax, [tcb + TCB_SND_UNA]
        mov     ecx, [tcb + TCB_SND_NXT]
        sub     ecx, [tcb + TCB_SND_UNA]
        cmp     eax, ecx
        ja      .no_ack
        mov     [tcb + TCB_SND_UNA], r11d
.no_ack:
        test    edx, edx
        jnz     .has_data
        test    r9d, TF_FIN
        jz      .done                           ; a bare ACK: nothing to answer
.has_data:
        cmp     r10d, [tcb + TCB_RCV_NXT]
        jne     .ack                            ; not the next byte: repeat our ACK
        ; In order: take what fits in the stream, then the FIN if everything fit.
        mov     ecx, [rx_max]                   ; room left in this response's home
        sub     ecx, [rx_len]
        cmp     ecx, edx
        jbe     .take
        mov     ecx, edx
.take:
        push    rsi
        push    rdi
        mov     rsi, r8
        mov     rdi, [rx_dst]                   ; rx_stream, or the component region
        mov     eax, [rx_len]
        add     rdi, rax
        mov     eax, ecx
        rep     movsb
        pop     rdi
        pop     rsi
        add     [rx_len], eax
        add     [tcb + TCB_RCV_NXT], eax
        cmp     eax, edx
        jne     .ack                            ; the rest waits for room
        test    r9d, TF_FIN
        jz      .ack
        inc     dword [tcb + TCB_RCV_NXT]
        mov     dword [tcb + TCB_PEER_FIN], 1
.ack:
        mov     al, TF_ACK
        xor     ecx, ecx
        mov     ebx, [tcb + TCB_SND_NXT]
        call    tcp_output
.done:
.drop:
        ret

; tcp_connect - a fresh port and initial sequence number, SYN sent and
; retransmitted after a second up to SYN_TRIES times. Returns EAX = 1
; established, or 0.
tcp_connect:
        inc     qword [obs_page + OBS_WIRE_CONNS]
        lea     rdi, [tcb]
        mov     ecx, TCB_SIZE / 4
        xor     eax, eax
        rep     stosd
        mov     dword [rx_len], 0
        movzx   eax, word [next_port]   ; a fresh port per question, from
        test    eax, eax                ; FIRST_PORT on the first
        jnz     .have_port
        mov     eax, FIRST_PORT
.have_port:
        mov     [tcb + TCB_LPORT], eax
        inc     eax
        mov     [next_port], ax
        rdtsc
        mov     [tcb + TCB_ISS], eax
        mov     [tcb + TCB_SND_UNA], eax
        inc     eax
        mov     [tcb + TCB_SND_NXT], eax        ; the SYN takes one number
        mov     dword [tcb + TCB_STATE], TS_SYN_SENT
        mov     r15d, SYN_TRIES
.try:
        mov     al, TF_SYN
        xor     ecx, ecx
        mov     ebx, [tcb + TCB_ISS]
        call    tcp_output
        mov     edx, TICKS_PER_SECOND
.wait:
        cmp     dword [tcb + TCB_STATE], TS_ESTABLISHED
        je      .yes
        cmp     dword [tcb + TCB_PEER_RST], 0
        jne     .no
        call    net_breathe
        dec     edx
        jnz     .wait
        dec     r15d
        jnz     .try
.no:
        mov     dword [tcb + TCB_STATE], TS_CLOSED
        xor     eax, eax
        ret
.yes:
        mov     eax, 1
        ret

; tcp_send - RSI = bytes, ECX = how many (at most one segment). Sent with
; PSH|ACK, retransmitted after a second up to DATA_TRIES times, until the
; peer acknowledges every byte. Returns EAX = 1 acknowledged, or 0.
tcp_send:
        mov     [send_ptr], rsi
        mov     [send_len], ecx
        ; The data occupies [snd_una, snd_una + len). snd_nxt advances past it
        ; now, so the peer's acknowledgement of it falls inside the window the
        ; ACK check accepts; each (re)transmission goes out from snd_una.
        mov     eax, [tcb + TCB_SND_UNA]
        add     eax, ecx
        mov     [tcb + TCB_SND_NXT], eax
        mov     [send_want], eax                ; acknowledged when snd_una reaches this
        mov     r15d, DATA_TRIES
.try:
        mov     rsi, [send_ptr]
        mov     ecx, [send_len]
        lea     rdi, [nic_tx_buf + TX_PAYLOAD + TCP_HDR]
        rep     movsb
        mov     al, TF_PSH | TF_ACK
        mov     ecx, [send_len]
        mov     ebx, [tcb + TCB_SND_UNA]        ; retransmit from the oldest unacked
        call    tcp_output
        mov     edx, TICKS_PER_SECOND
.wait:
        mov     eax, [tcb + TCB_SND_UNA]
        cmp     eax, [send_want]
        je      .yes
        cmp     dword [tcb + TCB_PEER_RST], 0
        jne     .no
        call    net_breathe
        dec     edx
        jnz     .wait
        dec     r15d
        jnz     .try
.no:
        xor     eax, eax
        ret
.yes:
        mov     eax, 1
        ret

; tcp_recv_response - waits for one whole response frame at [rx_dst]: the
; length prefix, then that many bytes, within [rx_deadline] breaths. Returns
; EAX = 1 with [rx_len] covering the frame, or 0 on a RST, a FIN before the
; frame is whole, a length above what [rx_max] can hold, or the deadline.
tcp_recv_response:
        mov     edx, [rx_deadline]
.loop:
        mov     eax, [rx_len]
        cmp     eax, 4
        jb      .more
        mov     rdi, [rx_dst]
        mov     ecx, [rdi]                      ; the length prefix
        mov     edi, [rx_max]
        sub     edi, 4
        cmp     ecx, edi                        ; above this response's cap
        ja      .no
        add     ecx, 4
        cmp     eax, ecx
        jae     .yes
.more:
        cmp     dword [tcb + TCB_PEER_RST], 0
        jne     .no
        cmp     dword [tcb + TCB_PEER_FIN], 0
        jne     .no                             ; finished without a whole frame
        call    net_breathe
        dec     edx
        jnz     .loop
.no:
        xor     eax, eax
        ret
.yes:
        mov     eax, 1
        ret

; tcp_close - our FIN, then up to a second for its acknowledgement; either
; way the connection is closed afterwards. A fresh port per question makes
; the rest of the close moot.
tcp_close:
        cmp     dword [tcb + TCB_STATE], TS_ESTABLISHED
        jne     .closed
        mov     al, TF_FIN | TF_ACK
        xor     ecx, ecx
        mov     ebx, [tcb + TCB_SND_NXT]
        call    tcp_output
        inc     dword [tcb + TCB_SND_NXT]       ; the FIN takes one number
        mov     dword [tcb + TCB_STATE], TS_FIN_SENT
        mov     edx, CLOSE_TICKS
.wait:
        mov     eax, [tcb + TCB_SND_UNA]
        cmp     eax, [tcb + TCB_SND_NXT]
        je      .closed
        cmp     dword [tcb + TCB_PEER_RST], 0
        jne     .closed
        call    net_breathe
        dec     edx
        jnz     .wait
.closed:
        mov     dword [tcb + TCB_STATE], TS_CLOSED
        ret

; umbilical_ask - RSI = the question, ECX = its length (1..REQUEST_MAX).
; ARP, connect, one request frame, one response frame, close. Returns
; EAX = 1 with the answer at rx_stream + 4 and its length at [rx_stream],
; or 0: no answer from the broker.
umbilical_ask:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [t_wire], rax
        call    umbilical_ask_inner
        push    rax
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [t_wire]
        add     [obs_page + OBS_WIRE_WAIT], rax
        pop     rax
        ret
umbilical_ask_inner:
        lea     rdi, [req_buf]
        mov     [rdi], ecx                      ; the frame: length, then bytes
        add     rdi, 4
        push    rcx
        rep     movsb
        pop     rcx
        add     ecx, 4
        mov     [req_len], ecx

        call    arp_resolve
        test    eax, eax
        jz      .fail
        call    tcp_connect
        test    eax, eax
        jz      .fail
        lea     rsi, [req_buf]
        mov     ecx, [req_len]
        call    tcp_send
        test    eax, eax
        jz      .fail_close
        call    tcp_recv_response
        test    eax, eax
        jz      .fail_close
        call    tcp_close
        mov     eax, 1
        ret
.fail_close:
        call    tcp_close
.fail:
        xor     eax, eax
        ret

; parse_marker - the line buffer, read by GERMLINE.md's rule ("What is a
; question, what is a request"). Returns EAX = '?' for a question, '!' for a
; request, or 0 for a note (the line buffer left for notebook_append). For a
; marker line RSI and ECX are the body - the bytes after the marker with
; leading and trailing spaces removed, cut at the wire's maximum - and the
; line buffer is emptied: a marker line is never a note. Clobbers RDX.
parse_marker:
        lea     rsi, [line_buf]
        mov     ecx, [line_len]
.lead:
        test    ecx, ecx
        jz      .note
        cmp     byte [rsi], ' '
        jne     .first
        inc     rsi
        dec     ecx
        jmp     .lead
.first:
        movzx   eax, byte [rsi]
        cmp     al, '?'
        je      .marker
        cmp     al, '!'
        jne     .note
.marker:
        inc     rsi                     ; past the marker
        dec     ecx
.body_lead:
        test    ecx, ecx
        jz      .trimmed
        cmp     byte [rsi], ' '
        jne     .body_trail
        inc     rsi
        dec     ecx
        jmp     .body_lead
.body_trail:                            ; ECX >= 1 and [RSI] is not a space here
        cmp     byte [rsi + rcx - 1], ' '
        jne     .trimmed
        dec     ecx
        jmp     .body_trail
.trimmed:
        mov     edx, QUESTION_MAX
        cmp     al, '?'
        je      .cap
        mov     edx, REQUEST_BODY_MAX
.cap:
        cmp     ecx, edx
        jbe     .done
        mov     ecx, edx
.done:
        mov     dword [line_len], 0
        ret
.note:
        xor     eax, eax
        ret

; ask_question - RSI = the question, ECX = its length. Sends it to the
; broker as UMBILICAL.md's request frame, shows the working indicator
; meanwhile, draws the answer or the no-answer line, discards any keys
; pressed during the wait, and prompts. An empty question sends nothing and
; says so. Console only: nothing here reaches the wire.
ask_question:
        test    ecx, ecx
        jnz     .ask
        lea     rsi, [msg_nothing_ask]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.ask:
        inc     qword [obs_page + OBS_QUESTIONS]
        mov     qword [obs_page + OBS_MODE], MODE_ASKING
        lea     rax, [rx_stream]        ; the answer lands in the 4 KB stream
        mov     [rx_dst], rax
        mov     dword [rx_max], RX_STREAM_MAX
        mov     dword [rx_deadline], RESPONSE_TICKS
        call    spinner_start
        call    umbilical_ask
        push    rax
        call    spinner_stop
        pop     rax
        test    eax, eax
        jz      .no_answer
        mov     ecx, [rx_stream]        ; the response frame: length, then bytes
        lea     rsi, [rx_stream + 4]
        call    draw_answer
        jmp     finish_line
.no_answer:
        lea     rsi, [msg_no_answer]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; grow_request - RSI = the body, ECX = its length. GERMLINE.md's grow
; request - the marker byte 0x01, then the body - goes to the broker with
; the response received straight into the component region under the 600 s
; deadline. A refusal is drawn like an answer; a component frame is checked
; against the document and run; anything else is named. An empty body
; sends nothing and says so. Console only.
grow_request:
        test    ecx, ecx
        jnz     .grow
        lea     rsi, [msg_nothing_grow]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.grow:
        call    app_close_if_running    ; one app at a time (GLASS.md)
        inc     qword [obs_page + OBS_REQUESTS]
        mov     qword [obs_page + OBS_MODE], MODE_GROWING
        call    body_is_install         ; "install ..." says so on the strip
        test    eax, eax
        jz      .mode_set
        mov     qword [obs_page + OBS_MODE], MODE_INSTALLING
.mode_set:
        lea     rdi, [grow_buf]
        mov     byte [rdi], 0x01        ; the grow marker
        inc     rdi
        push    rcx
        rep     movsb
        pop     rcx
        inc     ecx                     ; the marker counts
        lea     rsi, [grow_buf]
        lea     rax, [comp_region + COMP_RX_OFF]
        mov     [rx_dst], rax
        mov     dword [rx_max], COMP_RX_MAX
        mov     dword [rx_deadline], GROW_TICKS
        call    spinner_start
        call    umbilical_ask
        push    rax
        call    spinner_stop
        pop     rax
        test    eax, eax
        jz      .no_answer
        lea     rsi, [comp_region + COMP_RX_OFF]
        mov     ecx, [rsi]              ; N
        add     rsi, 4                  ; the content: the kind byte first
        test    ecx, ecx
        jz      .bad
        mov     al, [rsi]
        test    al, al
        jz      .refusal
        cmp     al, APP_KIND            ; kind 0x01 - a Stage 5 component -
        jne     .bad                    ; has no callbacks: bad component frame
        call    app_valid               ; RSI = the content, ECX = N
        test    eax, eax
        jz      .bad
        cmp     dword [rsi + APPH_NAME], 'part'     ; ring 8a: never over a part
        jne     .not_part
        cmp     byte [rsi + APPH_NAME + 4], '-'
        je      .bad
.not_part:
        cmp     byte [rsi + APPH_INSTALLED], 1
        jne     .run
        call    home_install            ; kept on the home image first (HOME.md)
.run:
        call    run_app
        jmp     finish_line
.refusal:
        inc     rsi
        dec     ecx
        call    draw_answer
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.no_answer:
        lea     rsi, [msg_no_answer]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.bad:
        lea     rsi, [msg_bad_frame]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; app_valid - RSI = an app frame's content (the kind byte first), ECX =
; its length N. EAX = 1 if it is what GLASS.md describes - ABI 2, source 0
; or 1, byte 3 zero, L in 16..cap, N = 96 + L, a name of 1..32 printable
; bytes NUL-padded, installed 0 or 1, bytes 41-43 zero, four choice slots
; each empty (all zero) or a printable key with a 1..12 byte printable
; NUL-padded label, packed from the first, and four callback offsets each
; below L - else 0. Preserves RSI and ECX; clobbers RAX, RDX, RDI, R8-R11.
app_valid:
        cmp     ecx, APP_HDR + BLOB_HDR
        jb      .no
        cmp     byte [rsi + APPH_ABI], APP_ABI
        jne     .no
        cmp     byte [rsi + APPH_SOURCE], 1
        ja      .no
        cmp     byte [rsi + 3], 0
        jne     .no
        mov     edx, [rsi + APPH_LEN]   ; L
        cmp     edx, BLOB_HDR
        jb      .no
        cmp     edx, COMP_BLOB_MAX
        ja      .no
        lea     eax, [rdx + APP_HDR]
        cmp     eax, ecx
        jne     .no
        ; the name: printable bytes, then NUL padding, at least one byte
        lea     rdi, [rsi + APPH_NAME]
        mov     r8d, APP_NAME_MAX
        call    padded_text
        test    eax, eax
        jz      .no
        cmp     byte [rsi + APPH_INSTALLED], 1
        ja      .no
        cmp     byte [rsi + APPH_INSTALLED + 1], 0
        jne     .no
        cmp     word [rsi + APPH_INSTALLED + 2], 0
        jne     .no
        ; the choices: packed from the first; an empty slot all zero
        lea     rdi, [rsi + APPH_CHOICES]
        call    choices_valid
        test    eax, eax
        jz      .no
        ; the blob's four offsets, each below L
        lea     rdi, [rsi + APP_HDR]
        mov     edx, [rsi + APPH_LEN]
        mov     r9d, 4
.offset:
        mov     eax, [rdi]
        cmp     eax, edx
        jae     .no
        add     rdi, 4
        dec     r9d
        jnz     .offset
        ; A blob that announces point (ring 6c, GLASS.md "An app is five
        ; callbacks, when it says so"): L at least 28, POINTER2 at 16, the
        ; u32 at 24 in [28, L). Without the magic it is a four-callback app.
        lea     rdi, [rsi + APP_HDR]
        call    blob_has_point          ; EAX = 1 with the magic, else 0
        test    eax, eax
        jz      .valid
        mov     eax, [rdi + CB_POINT]
        cmp     eax, POINT_HDR
        jb      .no
        cmp     eax, edx
        jae     .no
.valid:
        mov     eax, 1
        ret
.no:
        xor     eax, eax
        ret

; blob_has_point - RDI = a blob's first byte, EDX = its length L: EAX = 1
; when L >= 28 and bytes 16-23 read POINTER2, else 0. Preserves the rest.
blob_has_point:
        xor     eax, eax
        cmp     edx, POINT_HDR
        jb      .out
        push    rcx
        mov     rcx, [rdi + POINT_MAGIC_OFF]
        push    rdx
        mov     rdx, 'POINTER2'
        cmp     rcx, rdx
        pop     rdx
        pop     rcx
        jne     .out
        mov     eax, 1
.out:
        ret

; choices_valid - RDI = four 13-byte choice slots (a frame's, or a home
; entry's): EAX = 1 if each is empty (all zero) or a printable key with a
; 1..12 byte printable NUL-padded label, packed from the first - else 0.
; Preserves RDI; clobbers RAX, R8-R11.
choices_valid:
        push    rdi
        mov     r9d, APP_CHOICES
        xor     r10d, r10d              ; 1 once an empty slot was seen
.slot:
        movzx   eax, byte [rdi]
        test    al, al
        jnz     .used
        mov     r11d, APP_CHOICE_BYTES  ; every byte of an empty slot zero
.zero:
        cmp     byte [rdi + r11 - 1], 0
        jne     .no
        dec     r11d
        jnz     .zero
        mov     r10d, 1
        jmp     .next_slot
.used:
        test    r10d, r10d
        jnz     .no                     ; a used slot after an empty one
        cmp     al, 0x20
        jb      .no
        cmp     al, 0x7E
        ja      .no
        push    rdi
        inc     rdi
        mov     r8d, APP_LABEL_MAX
        call    padded_text
        pop     rdi
        test    eax, eax
        jz      .no
.next_slot:
        add     rdi, APP_CHOICE_BYTES
        dec     r9d
        jnz     .slot
        mov     eax, 1
        pop     rdi
        ret
.no:
        xor     eax, eax
        pop     rdi
        ret

; padded_text - RDI = a field of R8D bytes: EAX = 1 if it is one or more
; printable bytes followed only by NULs, else 0. Clobbers RAX, R8, R11.
padded_text:
        xor     r11d, r11d              ; bytes of text seen
.byte:
        test    r8d, r8d
        jz      .end
        movzx   eax, byte [rdi + r11]
        test    al, al
        jz      .pad
        cmp     al, 0x20
        jb      .bad
        cmp     al, 0x7E
        ja      .bad
        inc     r11d
        dec     r8d
        jmp     .byte
.pad:
        cmp     byte [rdi + r11], 0     ; the rest must be NUL
        jne     .bad
        inc     r11d
        dec     r8d
        jnz     .pad
.end:
        test    r11d, r11d
        jz      .bad
        movzx   eax, byte [rdi]         ; the first byte was text?
        test    al, al
        jz      .bad
        mov     eax, 1
        ret
.bad:
        xor     eax, eax
        ret

; run_app - the loader (GLASS.md, "Running an app"). The frame has been
; received into the component region and checked; the blob's first byte
; is at comp_region + APP_BLOB_OFF. The name and the choices are copied
; out of the header, the source counted, the app panel cleared, the mode,
; focus, strip name and choices row set, and init called with RDI = the
; service table. Clobbers registers freely.
run_app:
        lea     rsi, [comp_region + COMP_RX_OFF + 4]    ; the content
        lea     rdi, [obs_page + OBS_NAME]
        push    rsi
        add     rsi, APPH_NAME
        mov     ecx, APP_NAME_MAX
        rep     movsb
        pop     rsi
        push    rsi
        add     rsi, APPH_CHOICES
        lea     rdi, [app_choices]
        mov     ecx, APP_CHOICES * APP_CHOICE_BYTES
        rep     movsb
        pop     rsi
        cmp     dword [launch_home], 0  ; a launch from the home image received
        jne     .counted                ; no frame: neither counter moves
        cmp     byte [rsi + APPH_SOURCE], 0
        jne     .served
        inc     qword [obs_page + OBS_GROWS_GEN]
        jmp     .counted
.served:
        inc     qword [obs_page + OBS_GROWS_SERVED]
.counted:
        call    app_clear
        ; Does the blob announce point? A launch from the home image and a
        ; delivered frame alike: the blob is in the region either way.
        push    rsi
        lea     rdi, [comp_region + APP_BLOB_OFF]
        mov     edx, [rsi + APPH_LEN]
        call    blob_has_point
        mov     [app_has_point], eax
        pop     rsi
        mov     dword [app_running], 1
        mov     qword [obs_page + OBS_MODE], MODE_RUNNING
        mov     qword [obs_page + OBS_FOCUS], FOCUS_APP
        mov     qword [obs_page + OBS_STEPS], 0
        mov     qword [obs_page + OBS_STEP_LAST], 0
        mov     qword [obs_page + OBS_STEP_WORST], 0
        mov     qword [step_begin], 0
        call    choices_update
        mov     eax, CB_INIT
        lea     rdi, [svc_table]
        call    app_call
        ret

; app_call - EAX = the callback's slot in the blob's header (0, 4, 8, 12,
; or 24 for point); RDI, RSI, RDX = its arguments, untouched here. The call
; into the grown code: RSP 16-aligned, kept in memory because the callback
; may clobber every register but RSP.
app_call:
        lea     r11, [comp_region + APP_BLOB_OFF]
        mov     eax, [r11 + rax]        ; the offset
        add     rax, r11
        mov     [saved_rsp], rsp
        and     rsp, -16
        call    rax                     ; the grown code runs here
        mov     rsp, [saved_rsp]
        cld                             ; the contract says clear; be sure
        ret

; app_step_maybe - step, if at least STEP_GAP_MS have passed since the
; previous step began; timed for the obs page. Clobbers registers freely.
app_step_maybe:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rdx, rax
        sub     rdx, [step_begin]
        cmp     rdx, [step_gap]
        jb      .not_yet
        mov     [step_begin], rax
        mov     eax, CB_STEP
        xor     edi, edi
        call    app_call
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [step_begin]
        mov     [obs_page + OBS_STEP_LAST], rax
        cmp     rax, [obs_page + OBS_STEP_WORST]
        jbe     .no_worst
        mov     [obs_page + OBS_STEP_WORST], rax
.no_worst:
        inc     qword [obs_page + OBS_STEPS]
.not_yet:
        ret

; app_key - EDI = the key: the app's key callback.
app_key:
        mov     eax, CB_KEY
        call    app_call
        ret

; app_close_if_running - a request while an app runs closes it first.
app_close_if_running:
        cmp     dword [app_running], 0
        je      .none
        call    app_close
.none:
        ret

; app_close - exit called, the app panel cleared, the prompt's mode, focus
; and choices row back, the name empty. The conversation is untouched.
app_close:
        mov     eax, CB_EXIT
        xor     edi, edi
        call    app_call
        mov     dword [app_running], 0
        call    app_clear
        mov     qword [obs_page + OBS_MODE], MODE_PROMPT
        mov     qword [obs_page + OBS_FOCUS], FOCUS_PROMPT
        lea     rdi, [obs_page + OBS_NAME]
        mov     ecx, APP_NAME_MAX / 8
        xor     eax, eax
        rep     stosq
        call    choices_update
        ret

; choices_update - the choices row for the state (GLASS.md, "The choices
; row"): no app; the app with the keys (its first three choices, Esc exit,
; Tab prompt); the prompt with the keys beside a running app.
choices_update:
        call    hit_reset               ; the click targets follow the row (ring 6c)
        cmp     dword [trial_active], 0
        jne     .four                   ; a sitting: the four items of the state-3 row (TRIALS.md)
        cmp     dword [app_running], 0
        jne     .running
        ; No app: the markers, then up to three installed apps as "! <name>"
        ; in table order (HOME.md, "The choices row") - five items at most.
        lea     rdi, [choices_line]
        lea     rsi, [msg_choices_prompt]
        mov     ecx, msg_choices_prompt_len
        rep     movsb
        xor     eax, eax                ; "? ask" at 0-4, "! grow" at 8-13
        mov     edx, 4
        mov     ecx, HIT_KEY | '?' << 8
        call    hit_add
        mov     eax, 8
        mov     edx, 13
        mov     ecx, HIT_KEY | '!' << 8
        call    hit_add
        cmp     dword [home_present], 0
        je      .prompt_done
        xor     r8d, r8d                ; the entry index
        xor     r9d, r9d                ; items shown
.prompt_entry:
        cmp     r9d, APP_CHOICES_SHOWN
        jae     .prompt_done
        lea     rax, [home_valid]
        cmp     byte [rax + r8], 0
        je      .prompt_next
        push    rsi                     ; ring 8a: a part is not on the row
        lea     rsi, [home_table]
        mov     eax, r8d
        shl     eax, 8
        add     rsi, rax
        call    is_part_entry
        pop     rsi
        je      .prompt_next
        mov     eax, '   '              ; three spaces between items
        stosw
        mov     al, ' '
        stosb
        lea     rax, [choices_line]
        mov     r10, rdi
        sub     r10, rax                ; R10 = the item's first column
        mov     al, '!'
        stosb
        mov     al, ' '
        stosb
        lea     rsi, [home_table]
        mov     eax, r8d
        shl     eax, 8
        add     rsi, rax
        mov     ecx, APP_NAME_MAX
.prompt_name:
        lodsb
        test    al, al
        jz      .prompt_named
        stosb
        dec     ecx
        jnz     .prompt_name
.prompt_named:
        lea     rax, [choices_line]
        mov     rdx, rdi
        sub     rdx, rax
        dec     edx                     ; the item's last column
        mov     eax, r10d
        mov     ecx, r8d
        shl     ecx, 8
        or      ecx, HIT_LAUNCH         ; the launch of entry R8
        call    hit_add
        inc     r9d
.prompt_next:
        inc     r8d
        cmp     r8d, HOME_ENTRIES
        jb      .prompt_entry
.prompt_done:
        lea     rsi, [choices_line]
        mov     rcx, rdi
        sub     rcx, rsi
        call    choices_set
        jmp     .layout
.running:
        cmp     qword [obs_page + OBS_FOCUS], FOCUS_APP
        je      .app_keys
.four:
        lea     rsi, [msg_choices_prompt_app]
        mov     ecx, msg_choices_prompt_app_len
        call    choices_set
        ; "? ask   ! grow   Tab app   Esc exit": 0-4, 8-13, 17-23, 27-34.
        xor     eax, eax
        mov     edx, 4
        mov     ecx, HIT_KEY | '?' << 8
        call    hit_add
        mov     eax, 8
        mov     edx, 13
        mov     ecx, HIT_KEY | '!' << 8
        call    hit_add
        mov     eax, 17
        mov     edx, 23
        mov     ecx, HIT_KEY | 9 << 8
        call    hit_add
        mov     eax, 27
        mov     edx, 34
        mov     ecx, HIT_KEY | 0x1B << 8
        call    hit_add
        jmp     .layout
.app_keys:
        lea     rdi, [choices_line]
        lea     rsi, [app_choices]
        mov     r8d, APP_CHOICES_SHOWN
.choice:
        movzx   eax, byte [rsi]
        test    al, al
        jz      .choices_done
        lea     rdx, [choices_line]
        mov     r10, rdi
        sub     r10, rdx                ; R10 = the item's first column
        mov     r11d, eax               ; R11 = its key
        stosb                           ; the key
        mov     al, ' '
        stosb
        push    rsi
        inc     rsi
        mov     ecx, APP_LABEL_MAX
.label:
        lodsb
        test    al, al
        jz      .label_done
        stosb
        dec     ecx
        jnz     .label
.label_done:
        pop     rsi
        lea     rdx, [choices_line]
        push    rdi
        sub     rdi, rdx
        dec     edi                     ; the item's last column
        mov     edx, edi
        pop     rdi
        mov     eax, r10d
        mov     ecx, r11d
        shl     ecx, 8
        or      ecx, HIT_KEY
        call    hit_add
        mov     eax, '   '              ; three spaces between items
        stosw
        mov     al, ' '
        stosb
        add     rsi, APP_CHOICE_BYTES
        dec     r8d
        jnz     .choice
.choices_done:
        lea     rdx, [choices_line]
        mov     rax, rdi
        sub     rax, rdx                ; the tail's first column: "Esc exit" then "Tab prompt"
        mov     edx, eax
        add     edx, 7
        mov     ecx, HIT_KEY | 0x1B << 8
        call    hit_add
        add     eax, 11
        mov     edx, eax
        add     edx, 9
        mov     ecx, HIT_KEY | 9 << 8
        call    hit_add
        push    rdi
        lea     rsi, [msg_choices_app_tail]
        mov     ecx, msg_choices_app_tail_len
        rep     movsb
        pop     rax
        lea     rsi, [choices_line]
        mov     rcx, rdi
        sub     rcx, rsi
        call    choices_set
.layout:                                ; ring 7d (TRIALS.md, "Layout B - the boxes"):
        mov     rax, [obs_page + OBS_TRIAL_LAYOUT]      ; in a B block, or at the prompt when
        cmp     dword [trial_active], 0                 ; the verdict said B, the items become
        jne     .styled                                 ; boxes; ring 8t (TRIALS2.md, "Layout
        mov     rax, [obs_page + OBS_LAYOUT_DEFAULT]    ; G"): in a G block or cue, or by the
.styled:                                                ; default 2, B's zones as plain text
        test    rax, rax
        jz      .done
        xor     edx, edx
        cmp     rax, 2
        jne     .style
        mov     edx, 1
.style:
        mov     [row_style], edx
        call    row_to_boxes
.done:
        ret

; row_to_boxes - the row choices_update just built (row 0 of the choices
; surface, the hit table) redrawn as layout B: n = the items, w = C / n, box i at i*w with
; the last column of every box but the last a gap; the filled cells 0xA0,
; the label centred on row 0 inverse; the hit table's spans become the
; filled spans. Clobbers registers freely.
row_to_boxes:
        push    r13                     ; ring 8t: the style's three bytes
        push    r14
        push    r15
        mov     r13d, ' '               ; B: the gap background, the fill solid,
        mov     r14d, 0xA0              ; the label inverse
        mov     r15d, 0x80
        cmp     dword [row_style], 1
        jne     .styled
        mov     r13d, '|'               ; G: the gap a separator on both rows,
        mov     r14d, ' '               ; the zone plain, the label in normal
        xor     r15d, r15d              ; cells (TRIALS2.md, "Layout G")
.styled:
        mov     ecx, [hit_count]
        test    ecx, ecx
        jz      .out
        lea     rsi, [choices_cells]    ; the labels' source: row 0 as choices_set
        lea     rdi, [choices_line]     ; wrote it, copied aside before the fills
        mov     ecx, [scr_cols]         ; overwrite it (layout A's text lies within
        cmp     ecx, 128                ; the first 128 columns: five items at most)
        jbe     .copy
        mov     ecx, 128
.copy:
        rep     movsb
        mov     ecx, [hit_count]
        mov     eax, [scr_cols]
        xor     edx, edx
        div     ecx                     ; EAX = w
        mov     r8d, eax
        xor     r9d, r9d                ; the item
.item:
        cmp     r9d, [hit_count]
        jae     .dirty
        mov     eax, r9d
        imul    eax, r8d                ; first = i * w
        mov     r10d, eax
        lea     r11d, [rax + r8 - 1]    ; last = first + w - 1 ...
        mov     eax, r9d
        inc     eax
        cmp     eax, [hit_count]
        jne     .not_last
        mov     r11d, [scr_cols]
        dec     r11d                    ; ... or C - 1 for the last box
        mov     r12d, r11d              ; the filled last: the same
        jmp     .fill
.not_last:
        lea     r12d, [r11 - 1]         ; the gap: the box's last column, blank (B) or '|' (G)
        lea     rdi, [choices_cells]
        mov     [rdi + r11], r13b
        mov     eax, [scr_cols]
        add     eax, r11d
        mov     [rdi + rax], r13b
.fill:
        lea     rdi, [choices_cells]
        mov     ecx, r10d
.cell:
        cmp     ecx, r12d
        ja      .filled
        mov     [rdi + rcx], r14b
        mov     eax, [scr_cols]
        add     eax, ecx
        mov     [rdi + rax], r14b       ; row 1
        inc     ecx
        jmp     .cell
.filled:
        lea     rsi, [hit_table]        ; the label: choices_line[first..last] of entry i
        mov     eax, r9d
        shl     eax, 3
        add     rsi, rax
        movzx   ecx, word [rsi + HT_LAST]
        movzx   eax, word [rsi + HT_FIRST]
        sub     ecx, eax
        inc     ecx                     ; the label's length
        mov     edx, r12d
        sub     edx, r10d
        inc     edx                     ; the filled width
        cmp     ecx, edx                ; a label wider than its box (a narrow
        jbe     .centred                ; screen): its first `filled` characters
        mov     ecx, edx                ; from the box's first column (item 13)
        xor     edx, edx
        jmp     .placed
.centred:
        sub     edx, ecx
        shr     edx, 1
.placed:
        add     edx, r10d               ; the label's first column
        mov     [rsi + HT_FIRST], r10w  ; the target: the filled span
        mov     [rsi + HT_LAST], r12w
        lea     rsi, [choices_line]
        add     rsi, rax
.label:
        lodsb
        or      al, r15b
        mov     [rdi + rdx], al
        inc     edx
        dec     ecx
        jnz     .label
        inc     r9d
        jmp     .item
.dirty:
        mov     word [choices_dirty], 0x0101
.out:
        pop     r15
        pop     r14
        pop     r13
        ret

; draw_answer - RSI = bytes, ECX = how many: drawn through console_putc from
; the cursor, LF a new line, anything outside the wire's alphabet ignored
; (the broker never sends it). Console only.
draw_answer:
.draw:
        test    ecx, ecx
        jz      .done
        lodsb
        dec     ecx
        cmp     al, 10
        je      .draw_byte
        cmp     al, 0x20
        jb      .draw
        cmp     al, 0x7E
        ja      .draw
.draw_byte:
        call    console_putc
        jmp     .draw
.done:
        ret

; console_puts - RSI = a NUL-terminated string, drawn on the console only.
; Preserves everything.
console_puts:
        push    rax
        push    rsi
.next:
        lodsb
        test    al, al
        jz      .done
        call    console_putc
        jmp     .next
.done:
        pop     rsi
        pop     rax
        ret

; finish_line - after an answer, a refusal or a console line: a fresh line
; unless we already start one; the keys pressed meanwhile discarded (they
; showed nothing, so they do nothing - the screen owes the user no invisible
; debt); the prompt. Jumped to from the routines above, so its ret is theirs.
finish_line:
        mov     qword [obs_page + OBS_MODE], MODE_PROMPT
        cmp     dword [app_running], 0
        je      .mode_set
        mov     qword [obs_page + OBS_MODE], MODE_RUNNING
.mode_set:
        cmp     dword [cur_col], 0
        je      .discard
        mov     al, 10
        call    console_putc
.discard:
        cli
        mov     eax, [kbd_head]
        mov     [kbd_tail], eax
        mov     dword [kbd_e0], 0
        mov     eax, [mse_head]         ; presses made while the machine was
        mov     [mse_tail], eax         ; busy are dropped like those keys
        call    molt_discard_point      ; ring 8a: shadow's discard point
        sti
        call    molt_finish             ; ring 8a: the part's side of the discard
        call    console_prompt
        ret


; ---------------------------------------------------------------------------
; Ring 7d - the trials (stage7/TRIALS.md). A sitting: eight blocks of ten
; cues, each cue a console line "click: <word>" stamped by the glass core
; at the end of the frame that painted it; a button-1 press on the cued
; item is a hit timed from that stamp to the press's interrupt stamp, any
; other press a miss; 500 ms after a hit the next cue; 2000 ms between
; blocks; every event a note (NOTEBOOK.md's record) and a raw serial line;
; the sitting's table in the app panel; the verdict by the rule over the
; first three done sittings, read from the journal. The boot processor
; runs all of it from the main loop; the glass core only stamps the cue.
; ---------------------------------------------------------------------------

; line_is_reserved - EAX = 1 if the line's first word is "trial", or
; "trial" followed only by digits (TRIALS2.md, superseded sentence 1: it
; widens ring 7d's six bytes "trial "). The first word is the bytes before
; the first space, or the whole line. Preserves everything else.
line_is_reserved:
        xor     eax, eax
        cmp     dword [line_len], 5
        jb      .no
        push    rsi
        push    rdi
        push    rcx
        push    rdx
        lea     rsi, [line_buf]
        lea     rdi, [msg_trial_word]
        mov     ecx, 5
        repe    cmpsb
        jne     .not
        lea     rdx, [line_buf]         ; [label + reg] is never RIP-relative
        mov     ecx, 5
.digit:
        cmp     ecx, [line_len]
        jae     .yes                    ; the word ends the line
        movzx   eax, byte [rdx + rcx]
        cmp     al, ' '
        je      .yes                    ; the word ends at a space
        sub     al, '0'
        cmp     al, 9
        ja      .not                    ; "trials": not the word
        inc     ecx
        jmp     .digit
.yes:
        mov     eax, 1
        jmp     .out
.not:
        xor     eax, eax
.out:
        pop     rdx
        pop     rcx
        pop     rdi
        pop     rsi
.no:
        ret

; trial_start - "! trial" at the prompt (TRIALS.md, "A sitting, step by
; step"): the four refusals in order, else the sitting begins. Jumped to
; from bang_line; ends in finish_line on a refusal, returns otherwise (no
; prompt during a sitting).
trial_start:
        cmp     dword [hand_typing], 0  ; ring 9b: never by Claude's hands, before
        jne     hand_refuse             ; its own refusals (HANDS.md 6.3)
        cmp     qword [obs_page + OBS_MOUSE_ID], 0
        jne     .has_mouse
        lea     rsi, [msg_no_mouse]
        jmp     .refuse
.has_mouse:
        cmp     dword [app_running], 0
        je      .no_app
        lea     rsi, [msg_app_running]
        jmp     .refuse
.no_app:
        cmp     dword [trial_ended], 0
        je      .none_yet
        lea     rsi, [msg_one_sitting]
        jmp     .refuse
.none_yet:
        call    journal_scan            ; the verdict and the sitting count from disk
        cmp     dword [scan_verdict], 0
        je      .open
        lea     rsi, [msg_concluded]
.refuse:
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.open:
        mov     dword [trial_kind], 1   ; ring 8t: the notes' family for this sitting
        mov     eax, [scan_sittings]
        inc     eax
        mov     [obs_page + OBS_TRIAL_SITTING], rax
        lea     rsi, [msg_order_even]   ; the order by parity
        test    al, 1
        jz      .order
        lea     rsi, [msg_order_odd]
.order:
        mov     [trial_order], rsi
        lea     rdi, [note_buf]         ; "trial sitting n ORDER"
        lea     rsi, [msg_note_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rsi, [trial_order]
        call    str_copy
        mov     byte [rdi], 0
        call    note_emit
        call    console_note_line       ; "sitting n ORDER" on the console
        mov     qword [obs_page + OBS_MODE], MODE_TRIAL
        mov     dword [trial_active], 1
        mov     dword [trial_state], TS_NONE
        mov     qword [obs_page + OBS_TRIAL_HITS], 0
        mov     qword [obs_page + OBS_TRIAL_MISSES], 0
        mov     qword [obs_page + OBS_TRIAL_BLOCK], 1
        call    trial_block_layout
        call    choices_update          ; the four items in the block's layout
        mov     qword [obs_page + OBS_TRIAL_CUE], 1
        call    trial_cue_show
        ret

; console_note_line - the note in note_buf from its sixth byte, as a console
; line: "sitting n ORDER", "sitting n done", "sitting n aborted b",
; "verdict B". Preserves everything.
console_note_line:
        push    rax
        push    rsi
        lea     rsi, [note_buf + 6]
        cmp     dword [trial_kind], 2   ; ring 8t: "trial2 ..." from its eighth byte
        jne     .put
        lea     rsi, [note_buf + 7]
.put:
        call    console_puts
        mov     al, 10
        call    console_putc
        pop     rsi
        pop     rax
        ret

; trial_block_layout - OBS_TRIAL_LAYOUT from the order and OBS_TRIAL_BLOCK:
; the order's b-th letter with the space skipped. Clobbers RAX, RSI.
trial_block_layout:
        mov     rsi, [trial_order]
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        cmp     eax, 4
        jbe     .index
        inc     eax                     ; past the space: blocks 5-8 at bytes 5-8
.index:
        movzx   eax, byte [rsi + rax - 1]
        sub     eax, 'A'
        mov     [obs_page + OBS_TRIAL_LAYOUT], rax
        ret

; trial_cue_show - the cue at OBS_TRIAL_CUE of OBS_TRIAL_BLOCK: the target
; from the table, the console line, then cue_pending for the glass core.
; Clobbers RAX, RSI.
trial_cue_show:
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        dec     eax
        imul    eax, eax, TRIAL_CUES
        add     eax, [obs_page + OBS_TRIAL_CUE]
        dec     eax
        lea     rsi, [cue_table]
        movzx   eax, byte [rsi + rax]
        mov     [obs_page + OBS_TRIAL_TARGET], rax
        lea     rsi, [msg_click]
        call    console_puts
        imul    eax, eax, 5
        lea     rsi, [item_words]
        add     rsi, rax
        call    console_puts
        mov     al, 10
        call    console_putc
        mov     dword [trial_state], TS_CUE
        mov     qword [obs_page + OBS_CUE_PENDING], 1
        ret

; trial_press - EBX = the row, ECX = the column of a button-1 press in mode 5
; (TRIALS.md, "A press"): a hit on the cued item's target while the cue
; shows, a miss anywhere else, nothing while no cue shows. Clobbers
; registers freely.
trial_press:
        cmp     dword [trial_state], TS_CUE
        jne     .ret
        cmp     qword [obs_page + OBS_CUE_PENDING], 0
        jne     .ret                    ; not painted yet: no cue is showing
        mov     edx, [scr_rows]
        sub     edx, 2
        cmp     ebx, edx                ; the row, or its margin
        je      .row
        inc     edx
        cmp     ebx, edx
        jne     .miss
.row:
        call    choices_hit             ; EAX = kind or 0, EDX = the argument
        cmp     eax, HIT_KEY
        jne     .miss
        mov     eax, [obs_page + OBS_TRIAL_TARGET]
        lea     rsi, [target_args]
        movzx   eax, byte [rsi + rax]
        cmp     eax, edx
        jne     .miss
        mov     rax, [mse_cur + ME_STAMP]       ; a hit: the press's stamp minus the cue's
        cmp     rax, [obs_page + OBS_CUE_STAMP] ; a packet stamped before the cue's frame
        jb      .ret                            ; end saw no cue: counted, nothing more (item 13)
        sub     rax, [obs_page + OBS_CUE_STAMP]
        mov     [obs_page + OBS_HIT_LAST], rax
        cmp     rax, [obs_page + OBS_HIT_WORST]
        jbe     .no_worst
        mov     [obs_page + OBS_HIT_WORST], rax
.no_worst:
        xor     edx, edx
        div     qword [tsc_per_ms]      ; RAX = ms
        mov     ecx, [obs_page + OBS_TRIAL_CUE]
        lea     rsi, [trial_ms]
        mov     [rsi + rcx*4 - 4], eax
        mov     [trial_cur_ms], eax
        inc     qword [obs_page + OBS_TRIAL_HITS]
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], 0
        je      .hit_counted            ; ring 8t: the sitting's hits over blocks 1-8
        inc     dword [t2_hits]
.hit_counted:
        mov     eax, 1
        call    note_cue
        mov     rax, [mse_cur + ME_STAMP]       ; the pause, from the press
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, TRIAL_PAUSE_MS
        add     rax, rcx
        mov     [trial_until], rax
        mov     dword [trial_state], TS_PAUSE
        ret
.miss:
        inc     qword [obs_page + OBS_TRIAL_MISSES]
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], 0
        je      .miss_counted           ; ring 8t: and its misses
        inc     dword [t2_misses]
.miss_counted:
        xor     eax, eax
        call    note_cue
.ret:
        ret

; trial_step - called from the main loop every turn of a sitting: the
; pause's end (the next cue, or the block's end), the rest's end (the next
; block). Clobbers registers freely.
trial_step:
        cmp     dword [trial_kind], 2   ; ring 8t: trial two's sitting
        je      trial2_step
        mov     eax, [trial_state]
        cmp     eax, TS_PAUSE
        je      .timed
        cmp     eax, TS_REST
        jne     .ret
.timed:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, [trial_until]
        jb      .ret
        cmp     dword [trial_state], TS_REST
        je      .rest_over
        cmp     qword [obs_page + OBS_TRIAL_CUE], TRIAL_CUES
        jae     .block_end
        inc     qword [obs_page + OBS_TRIAL_CUE]
        call    trial_cue_show
        ret
.block_end:
        call    trial_block_note        ; the median, the note, the row blank
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], TRIAL_BLOCKS
        jae     .sitting_end
        lea     rdi, [note_buf]         ; "block b of 8 - rest" on the console
        lea     rsi, [msg_block_w]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_BLOCK]
        call    put_dec
        lea     rsi, [msg_of8_rest]
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [note_buf]
        call    console_puts
        mov     al, 10
        call    console_putc
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, TRIAL_REST_MS
        add     rax, rcx
        mov     [trial_until], rax
        mov     dword [trial_state], TS_REST
        ret
.sitting_end:
        call    trial_sitting_done
        ret
.rest_over:
        inc     qword [obs_page + OBS_TRIAL_BLOCK]
        call    trial_block_layout
        mov     qword [obs_page + OBS_TRIAL_HITS], 0
        mov     qword [obs_page + OBS_TRIAL_MISSES], 0
        call    choices_update
        mov     qword [obs_page + OBS_TRIAL_CUE], 1
        call    trial_cue_show
.ret:
        ret

; trial_block_note - the block's end: the median of its ten hits, the
; record for the table, the note and its line, the cue cleared, the row
; blank with no targets. Clobbers registers freely.
trial_block_note:
        call    trial_median            ; EAX = the median
        mov     [trial_med], eax
        mov     ecx, [obs_page + OBS_TRIAL_BLOCK]
        dec     ecx
        imul    ecx, ecx, BLK_ENTRY
        lea     rsi, [blk_this]
        add     rsi, rcx
        mov     [rsi + BLK_MED], eax
        mov     eax, [obs_page + OBS_TRIAL_MISSES]
        mov     [rsi + BLK_MISSES], al
        mov     eax, [obs_page + OBS_TRIAL_LAYOUT]
        mov     [rsi + BLK_LAYOUT], al
        lea     rdi, [note_buf]         ; "trial block s b L 10 m med"
        lea     rsi, [msg_note_block]
        call    str_copy
        call    put_sbl
        mov     eax, TRIAL_CUES
        call    put_dec
        mov     al, ' '
        stosb
        mov     rax, [obs_page + OBS_TRIAL_MISSES]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [trial_med]
        call    put_dec
        mov     byte [rdi], 0
        call    note_emit
        mov     qword [obs_page + OBS_TRIAL_CUE], 0
        mov     dword [trial_state], TS_NONE
        call    hit_reset
        xor     ecx, ecx
        call    choices_set             ; both rows blank
        ret

; trial_median - EAX = the median of trial_ms: the ten sorted, the mean of
; the fifth and sixth rounded down (TRIALS.md, "The median"). Clobbers
; RCX, RDX, RSI, RDI.
trial_median:
        lea     rsi, [trial_ms]
        lea     rdi, [sort_buf]
        mov     ecx, TRIAL_CUES
        rep     movsd
        lea     rsi, [sort_buf]
        mov     ecx, 1                  ; insertion sort
.outer:
        cmp     ecx, TRIAL_CUES
        jae     .sorted
        mov     eax, [rsi + rcx*4]
        mov     edx, ecx
.inner:
        test    edx, edx
        jz      .place
        cmp     [rsi + rdx*4 - 4], eax
        jbe     .place
        push    rax
        mov     eax, [rsi + rdx*4 - 4]
        mov     [rsi + rdx*4], eax
        pop     rax
        dec     edx
        jmp     .inner
.place:
        mov     [rsi + rdx*4], eax
        inc     ecx
        jmp     .outer
.sorted:
        mov     eax, [rsi + 16]
        add     eax, [rsi + 20]
        shr     eax, 1
        ret

; trial_sitting_done - after block 8: the done note and line, the table,
; the verdict scan and, at the third done sitting, the verdict; then the
; close. Clobbers registers freely.
trial_sitting_done:
        lea     rdi, [note_buf]         ; "trial sitting n done"
        lea     rsi, [msg_note_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        lea     rsi, [msg_done_w]
        call    str_copy
        mov     byte [rdi], 0
        call    note_emit
        call    console_note_line
        mov     ecx, TRIAL_BLOCKS
        lea     rsi, [msg_done_row]
        call    trial_table
        call    journal_scan
        cmp     dword [scan_done_count], 3
        jb      .close
        call    trial_verdict           ; EAX = 0 A, 1 B
        mov     [obs_page + OBS_LAYOUT_DEFAULT], rax
        lea     rdi, [note_buf]         ; "trial verdict L"
        lea     rsi, [msg_note_verdict]
        call    str_copy
        mov     al, 'A'
        add     al, [obs_page + OBS_LAYOUT_DEFAULT]
        stosb
        mov     byte [rdi], 0
        call    note_emit
        call    console_note_line
        mov     ebx, TRIAL_BLOCKS + 2   ; the table's last row: "verdict L"
        lea     rsi, [note_buf + 6]
        call    panel_line
.close:
        call    trial_close
        ret

; trial_abort - Esc in mode 5: the aborted note and line, the table of the
; completed blocks, the close. Clobbers registers freely.
trial_abort:
        cmp     dword [trial_kind], 2   ; ring 8t: trial two's abort
        je      trial2_abort
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        cmp     dword [trial_state], TS_REST
        jne     .block
        inc     eax                     ; during a rest: the block that would follow
.block:
        mov     [abort_block], eax
        lea     rdi, [note_buf]         ; "trial sitting n aborted b"
        lea     rsi, [msg_note_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        lea     rsi, [msg_aborted_w]
        call    str_copy
        mov     eax, [abort_block]
        call    put_dec
        mov     byte [rdi], 0
        call    note_emit
        call    console_note_line
        mov     ecx, [abort_block]
        dec     ecx                     ; the completed blocks
        push    rcx
        lea     rdi, [last_buf]         ; "aborted b" - its own buffer: trial_table
        push    rdi                     ; builds every other row in row_buf
        lea     rsi, [msg_aborted_row]
        call    str_copy
        mov     eax, [abort_block]
        call    put_dec
        mov     byte [rdi], 0
        pop     rsi
        pop     rcx
        call    trial_table
        call    trial_close
        ret

; trial_close - the sitting is over: the flags, the fields, the prompt's
; row, then finish_line (mode 0, the prompt, the rings discarded).
trial_close:
        mov     dword [trial_active], 0
        mov     dword [trial_ended], 1
        mov     dword [trial_state], TS_NONE
        mov     qword [obs_page + OBS_TRIAL_BLOCK], 0
        mov     qword [obs_page + OBS_TRIAL_CUE], 0
        mov     qword [obs_page + OBS_MODE], MODE_PROMPT
        call    choices_update
        jmp     finish_line

; trial_table - ECX = the completed blocks, RSI = the last row's text: the
; sitting's table in the app panel (TRIALS.md, "The app panel's table"):
; row 0 "sitting n ORDER", rows 1..ECX "b L 10 m med", then the last row.
; Clobbers registers freely.
trial_table:
        push    rsi
        push    rcx
        call    app_clear
        lea     rdi, [row_buf]          ; row 0
        lea     rsi, [msg_sitting_row]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rsi, [trial_order]
        call    str_copy
        mov     byte [rdi], 0
        xor     ebx, ebx
        lea     rsi, [row_buf]
        call    panel_line
        pop     rcx
        xor     ebx, ebx
.block:
        cmp     ebx, ecx
        jae     .last
        push    rcx
        push    rbx
        lea     rdi, [row_buf]          ; "b L 10 m med"
        lea     eax, [rbx + 1]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, ebx
        imul    eax, eax, BLK_ENTRY
        lea     rsi, [blk_this]
        add     rsi, rax
        mov     al, 'A'
        add     al, [rsi + BLK_LAYOUT]
        stosb
        mov     al, ' '
        stosb
        push    rsi
        mov     eax, TRIAL_CUES
        call    put_dec
        mov     al, ' '
        stosb
        pop     rsi
        movzx   eax, byte [rsi + BLK_MISSES]
        push    rsi
        call    put_dec
        mov     al, ' '
        stosb
        pop     rsi
        mov     eax, [rsi + BLK_MED]
        call    put_dec
        mov     byte [rdi], 0
        pop     rbx
        lea     rsi, [row_buf]
        push    rbx
        inc     ebx
        call    panel_line
        pop     rbx
        pop     rcx
        inc     ebx
        jmp     .block
.last:
        pop     rsi
        inc     ebx
        call    panel_line
        ret

; panel_line - EBX = a panel row, RSI = a NUL-terminated text: into the app
; surface from column 0. Preserves RBX, RSI.
panel_line:
        push    rax
        push    rcx
        push    rsi
        xor     ecx, ecx
.char:
        lodsb
        test    al, al
        jz      .done
        movzx   eax, al
        call    app_put
        inc     ecx
        jmp     .char
.done:
        pop     rsi
        pop     rcx
        pop     rax
        ret

; note_cue - EAX = 1 for a hit (trial_cur_ms), 0 for a miss: the cue's note
; "trial s b L c ms|miss" journaled and on serial. Clobbers registers.
note_cue:
        push    rax
        lea     rdi, [note_buf]
        lea     rsi, [msg_note_trial]
        cmp     dword [trial_kind], 2   ; ring 8t: "trial2 s b L c ms|miss"
        jne     .prefix
        lea     rsi, [msg_note2_trial]
.prefix:
        call    str_copy
        call    put_sbl
        mov     rax, [obs_page + OBS_TRIAL_CUE]
        call    put_dec
        mov     al, ' '
        stosb
        pop     rax
        test    eax, eax
        jz      .miss
        mov     eax, [trial_cur_ms]
        call    put_dec
        jmp     .end
.miss:
        lea     rsi, [msg_miss]
        call    str_copy
.end:
        mov     byte [rdi], 0
        call    note_emit
        ret

; put_sbl - RDI = destination: "s b L " from the page; RDI advanced.
put_sbl:
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rax, [obs_page + OBS_TRIAL_BLOCK]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rax, [obs_page + OBS_TRIAL_LAYOUT]
        lea     rdx, [layout_letters]   ; ring 8t: 0 A, 1 B, 2 G
        mov     al, [rdx + rax]
        stosb
        mov     al, ' '
        stosb
        ret

; note_emit - note_buf (NUL-terminated) becomes the next record on the
; notebook through notebook_append, and goes out raw on serial as "trial:"
; followed by the note from its sixth byte (TRIALS.md, "The serial
; lines"). Clobbers RAX, RCX, RSI, RDI.
note_emit:
        lea     rsi, [note_buf]
        lea     rdi, [line_buf]
        xor     ecx, ecx
.copy:
        lodsb
        test    al, al
        jz      .copied
        stosb
        inc     ecx
        jmp     .copy
.copied:
        mov     [line_len], ecx
        call    notebook_append         ; empties line_len
        lea     rdi, [serial_buf]
        mov     dword [rdi], 'tria'
        cmp     dword [trial_kind], 2   ; ring 8t: "trial2:" and the note from its seventh byte
        je      .two
        mov     word [rdi + 4], 'l:'
        add     rdi, 6
        lea     rsi, [note_buf + 5]
        jmp     .line
.two:
        mov     word [rdi + 4], 'l2'
        mov     byte [rdi + 6], ':'
        add     rdi, 7
        lea     rsi, [note_buf + 6]
.line:
        call    str_copy
        mov     al, 13
        stosb
        mov     al, 10
        stosb
        mov     byte [rdi], 0
        lea     rsi, [serial_buf]
        call    serial_raw_puts
        ret

; note_verdict_check - sector_buf holds a record (notebook_replay's walk):
; a "trial verdict L" note sets layout_default (the last one wins).
; Preserves everything.
note_verdict_check:
        push    rax
        cmp     word [sector_buf + 8], 15
        jne     .out
        cmp     dword [sector_buf + NB_TEXT_OFF], 'tria'
        jne     .out
        cmp     word [sector_buf + NB_TEXT_OFF + 4], 'l '   ; as journal_scan judges it (item 13)
        jne     .out
        cmp     dword [sector_buf + NB_TEXT_OFF + 6], 'verd'
        jne     .out
        cmp     dword [sector_buf + NB_TEXT_OFF + 10], 'ict '
        jne     .out
        movzx   eax, byte [sector_buf + NB_TEXT_OFF + 14]
        sub     eax, 'A'
        cmp     eax, 1
        ja      .out
        mov     [obs_page + OBS_LAYOUT_DEFAULT], rax
.out:
        pop     rax
        ret

; journal_scan - one walk of the journal from disk (TRIALS.md, "Where the
; verdict lives"): scan_verdict (0 none, 1 A, 2 B, the last), scan_sittings
; (the sitting-start notes), and the block records of the first three done
; sittings in done_blocks with scan_done_count. Clobbers registers freely.
journal_scan:
        mov     dword [scan_verdict], 0
        mov     dword [scan_sittings], 0
        mov     dword [scan_done_count], 0
        mov     ebx, 1
.note:
        cmp     ebx, [nb_count]
        ja      .done
        mov     eax, VBLK_T_IN
        lea     rdi, [sector_buf]
        call    disk_rw
        lea     rsi, [sector_buf + NB_TEXT_OFF]
        movzx   ecx, word [sector_buf + 8]
        cmp     ecx, 15
        jb      .next
        cmp     dword [rsi], 'tria'
        jne     .next
        cmp     word [rsi + 4], 'l '
        jne     .next
        cmp     dword [rsi + 6], 'verd'
        je      .verdict
        cmp     dword [rsi + 6], 'sitt'
        je      .sitting
        cmp     dword [rsi + 6], 'bloc'
        je      .block
        jmp     .next
.verdict:
        cmp     ecx, 15
        jne     .next
        movzx   eax, byte [rsi + 14]
        sub     eax, 'A'
        inc     eax
        mov     [scan_verdict], eax
        jmp     .next
.sitting:
        add     rsi, 14
        call    parse_dec               ; n
        inc     rsi                     ; the word after
        cmp     dword [rsi], 'done'
        je      .done_note
        cmp     dword [rsi], 'ABBA'
        je      .start
        cmp     dword [rsi], 'BAAB'
        jne     .next
.start:
        inc     dword [scan_sittings]
        lea     rdi, [cur_blocks]
        mov     ecx, TRIAL_BLOCKS * BLK_ENTRY / 8
        xor     eax, eax
        rep     stosq
        jmp     .next
.done_note:
        mov     eax, [scan_done_count]
        cmp     eax, 3
        jae     .next
        imul    eax, eax, TRIAL_BLOCKS * BLK_ENTRY
        lea     rdi, [done_blocks]
        add     rdi, rax
        lea     rsi, [cur_blocks]
        mov     ecx, TRIAL_BLOCKS * BLK_ENTRY / 8
        rep     movsq
        inc     dword [scan_done_count]
        jmp     .next
.block:
        add     rsi, 12
        call    parse_dec               ; s
        inc     rsi
        call    parse_dec               ; b
        mov     r10d, eax
        inc     rsi
        movzx   r11d, byte [rsi]        ; L
        sub     r11d, 'A'
        add     rsi, 2
        call    parse_dec               ; hits
        inc     rsi
        call    parse_dec               ; misses
        mov     r12d, eax
        inc     rsi
        call    parse_dec               ; the median
        dec     r10d
        imul    r10d, r10d, BLK_ENTRY
        lea     rdi, [cur_blocks]
        add     rdi, r10
        mov     [rdi + BLK_MED], eax
        mov     [rdi + BLK_MISSES], r12b
        mov     [rdi + BLK_LAYOUT], r11b
.next:
        inc     ebx
        jmp     .note
.done:
        ret

; trial_verdict - EAX = 1 (B) or 0 (A) by the rule over done_blocks: wins
; for B at least 10 of 12 and B's misses not greater than A's.
trial_verdict:
        xor     r8d, r8d                ; wins
        xor     r9d, r9d                ; A's misses
        xor     r10d, r10d              ; B's misses
        lea     rsi, [done_blocks]
        mov     ecx, 3 * 4              ; the pairs
.pair:
        mov     eax, [rsi + BLK_MED]            ; the first block
        movzx   edx, byte [rsi + BLK_MISSES]
        mov     r11d, [rsi + BLK_ENTRY + BLK_MED]   ; the second
        movzx   r12d, byte [rsi + BLK_ENTRY + BLK_MISSES]
        cmp     byte [rsi + BLK_LAYOUT], 0
        je      .a_first
        xchg    eax, r11d                       ; A = the second, B = the first
        xchg    edx, r12d
.a_first:                               ; EAX/EDX = A's median/misses, R11/R12 = B's
        cmp     r11d, eax
        jae     .no_win
        inc     r8d
.no_win:
        add     r9d, edx
        add     r10d, r12d
        add     rsi, 2 * BLK_ENTRY
        dec     ecx
        jnz     .pair
        xor     eax, eax
        cmp     r8d, 10
        jb      .out
        cmp     r10d, r9d
        ja      .out
        mov     eax, 1
.out:
        ret


; ---------------------------------------------------------------------------
; Ring 8t - trial two (trials/TRIALS2.md): layout G against layout B. A
; sitting: the warm-up (block 0, ten cues, the order's first letter's layout
; for cues 1-5 and the other for 6-10) and eight blocks of twenty cues; the
; cue, its stamp, the press and the pause are trial one's; 5000 ms between
; blocks; each block's score (the middle sixteen of its twenty hits summed,
; over sixteen, plus 100 a miss); the notes "trial2 ..." and their raw lines
; "trial2: ..."; at the end the done note, the verdict note at the fourth
; done sitting, the question, the preference, the counts - never a time or
; a score before the verdict - the flush and the saved line.
; ---------------------------------------------------------------------------

; trial2_start - "! trial 2", or Enter on an empty line while trial two is
; in progress (TRIALS2.md, "A sitting, step by step"): the five refusals in
; order, else the sitting begins. Ends in finish_line on a refusal, returns
; otherwise (no prompt during a sitting).
trial2_start:
        cmp     dword [hand_typing], 0  ; ring 9b: never by Claude's hands, by either
        jne     hand_refuse             ; road, before its own refusals (HANDS.md 6.3)
        cmp     qword [obs_page + OBS_MOUSE_ID], 0
        jne     .has_mouse
        cmp     dword [part_state], ST_LIVE     ; a live part reset the mouse itself: the
        je      .has_mouse                      ; seed's mouse_id stays 0 (TRIALS2.md)
        lea     rsi, [msg_no_mouse]
        jmp     .refuse
.has_mouse:
        cmp     dword [app_running], 0
        je      .no_app
        lea     rsi, [msg_app_running]
        jmp     .refuse
.no_app:
        cmp     dword [trial_ended], 0  ; either trial's sitting ended this boot
        je      .none_yet
        lea     rsi, [msg_one_sitting]
        jmp     .refuse
.none_yet:
        call    journal_scan2           ; the verdict, the count, the slot, from disk
        cmp     dword [scan2_verdict], 0
        je      .not_concluded
        lea     rsi, [msg_concluded2]
        jmp     .refuse
.not_concluded:
        mov     eax, [scan2_slot]       ; the i8042 slot by its notes (PARTS.md)
        cmp     eax, ST_SHADOW
        je      .part
        cmp     eax, ST_LIVE
        jne     .open
.part:
        lea     rsi, [msg_part_slot]
.refuse:
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.open:
        mov     dword [trial_kind], 2
        mov     qword [obs_page + OBS_TRIAL_NUMBER], 2
        mov     eax, [scan2_sittings]
        inc     eax
        mov     [obs_page + OBS_TRIAL_SITTING], rax
        mov     [t2_sittings], eax      ; its note is about to be on the notebook
        lea     rsi, [msg_order2_even]  ; the order by parity
        test    al, 1
        jz      .order
        lea     rsi, [msg_order2_odd]
.order:
        mov     [trial_order], rsi
        lea     rdi, [note_buf]         ; "trial2 sitting n ORDER"
        lea     rsi, [msg_note2_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rsi, [trial_order]
        call    str_copy
        mov     byte [rdi], 0
        call    note_emit
        call    app_clear
        call    console_note_line       ; "sitting n ORDER" on the console
        mov     qword [obs_page + OBS_MODE], MODE_TRIAL
        mov     dword [trial_active], 1
        mov     dword [trial_state], TS_NONE
        mov     dword [t2_hits], 0
        mov     dword [t2_misses], 0
        mov     dword [t2_vnow], 0
        mov     qword [obs_page + OBS_TRIAL_HITS], 0
        mov     qword [obs_page + OBS_TRIAL_MISSES], 0
        mov     qword [obs_page + OBS_TRIAL_BLOCK], 0
        mov     qword [obs_page + OBS_TRIAL_CUE], 1
        call    trial2_cue_layout
        call    choices_update          ; the four items in the warm-up's first layout
        call    trial2_cue_show
        ret

; trial2_cue_layout - OBS_TRIAL_LAYOUT for the cue at OBS_TRIAL_CUE of
; OBS_TRIAL_BLOCK: in a block, the order's b-th letter with the space
; skipped; in the warm-up, the first letter for cues 1-5 and the other for
; 6-10. G is 2, B is 1. Clobbers RAX, RDX, RSI.
trial2_cue_layout:
        mov     rsi, [trial_order]
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        test    eax, eax
        jnz     .block
        movzx   eax, byte [rsi]
        cmp     qword [obs_page + OBS_TRIAL_CUE], T2_WARMUP / 2
        jbe     .letter
        xor     al, 'G' ^ 'B'           ; the other letter
        jmp     .letter
.block:
        cmp     eax, 4
        jbe     .index
        inc     eax                     ; past the space: blocks 5-8 at bytes 5-8
.index:
        movzx   eax, byte [rsi + rax - 1]
.letter:
        mov     edx, 2
        cmp     al, 'G'
        je      .set
        mov     edx, 1
.set:
        mov     [obs_page + OBS_TRIAL_LAYOUT], rdx
        ret

; trial2_cue_show - the cue at OBS_TRIAL_CUE of OBS_TRIAL_BLOCK from
; cue_table2 (the warm-up's ten, then twenty a block): the target, the
; console line, then cue_pending for the glass core. Clobbers RAX, RSI.
trial2_cue_show:
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        test    eax, eax
        jz      .warm
        dec     eax
        imul    eax, eax, T2_CUES
        add     eax, T2_WARMUP
.warm:
        add     eax, [obs_page + OBS_TRIAL_CUE]
        dec     eax
        lea     rsi, [cue_table2]
        movzx   eax, byte [rsi + rax]
        mov     [obs_page + OBS_TRIAL_TARGET], rax
        lea     rsi, [msg_click]
        call    console_puts
        imul    eax, eax, 5
        lea     rsi, [item_words]
        add     rsi, rax
        call    console_puts
        mov     al, 10
        call    console_putc
        mov     dword [trial_state], TS_CUE
        mov     qword [obs_page + OBS_CUE_PENDING], 1
        ret

; trial2_step - trial_step for trial two: the pause's end (the next cue, the
; warm-up's second half in the other layout, or the block's end), the
; rest's end (the next block). Nothing in the question. Clobbers registers.
trial2_step:
        mov     eax, [trial_state]
        cmp     eax, TS_PAUSE
        je      .timed
        cmp     eax, TS_REST
        jne     .ret
.timed:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, [trial_until]
        jb      .ret
        cmp     dword [trial_state], TS_REST
        je      .rest_over
        mov     ecx, T2_CUES            ; the pause's end
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], 0
        jne     .count
        mov     ecx, T2_WARMUP
.count:
        cmp     [obs_page + OBS_TRIAL_CUE], rcx
        jae     .block_end
        inc     qword [obs_page + OBS_TRIAL_CUE]
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], 0
        jne     .show
        cmp     qword [obs_page + OBS_TRIAL_CUE], T2_WARMUP / 2 + 1
        jne     .show
        call    trial2_cue_layout       ; the warm-up's second half: the other layout
        call    choices_update
.show:
        call    trial2_cue_show
        ret
.block_end:
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], 0
        jne     .scored
        mov     qword [obs_page + OBS_TRIAL_CUE], 0     ; the warm-up's end: no note,
        mov     dword [trial_state], TS_NONE            ; the row blank, the rest
        call    hit_reset
        xor     ecx, ecx
        call    choices_set
        lea     rsi, [msg_warmup_rest]
        call    console_puts
        mov     al, 10
        call    console_putc
        jmp     .rest
.scored:
        call    trial2_block_note       ; the score, the note, the row blank
        cmp     qword [obs_page + OBS_TRIAL_BLOCK], TRIAL_BLOCKS
        jae     .sitting_end
        lea     rdi, [note_buf]         ; "block b of 8 - rest" on the console
        lea     rsi, [msg_block_w]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_BLOCK]
        call    put_dec
        lea     rsi, [msg_of8_rest]
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [note_buf]
        call    console_puts
        mov     al, 10
        call    console_putc
.rest:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, T2_REST_MS
        add     rax, rcx
        mov     [trial_until], rax
        mov     dword [trial_state], TS_REST
        ret
.sitting_end:
        call    trial2_sitting_done
        ret
.rest_over:
        inc     qword [obs_page + OBS_TRIAL_BLOCK]
        mov     qword [obs_page + OBS_TRIAL_CUE], 1
        call    trial2_cue_layout
        mov     qword [obs_page + OBS_TRIAL_HITS], 0
        mov     qword [obs_page + OBS_TRIAL_MISSES], 0
        call    choices_update
        call    trial2_cue_show
.ret:
        ret

; trial2_block_note - a block's end: the score of its twenty hits, the note
; "trial2 block s b L 20 m score" and its line, the cue cleared, the row
; blank with no targets. Clobbers registers freely.
trial2_block_note:
        call    trial2_score
        mov     [trial_med], eax
        lea     rdi, [note_buf]
        lea     rsi, [msg_note2_block]
        call    str_copy
        call    put_sbl
        mov     eax, T2_CUES
        call    put_dec
        mov     al, ' '
        stosb
        mov     rax, [obs_page + OBS_TRIAL_MISSES]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [trial_med]
        call    put_dec
        mov     byte [rdi], 0
        call    note_emit
        mov     qword [obs_page + OBS_TRIAL_CUE], 0
        mov     dword [trial_state], TS_NONE
        call    hit_reset
        xor     ecx, ecx
        call    choices_set             ; both rows blank
        ret

; trial2_score - EAX = the block score of trial_ms (TRIALS2.md, "The block
; score"): the twenty sorted, the fastest two and the slowest two dropped,
; the middle sixteen summed and divided by sixteen, plus 100 a miss.
; Clobbers RCX, RDX, RSI, RDI.
trial2_score:
        lea     rsi, [trial_ms]
        lea     rdi, [sort_buf]
        mov     ecx, T2_CUES
        rep     movsd
        lea     rsi, [sort_buf]
        mov     ecx, 1                  ; insertion sort
.outer:
        cmp     ecx, T2_CUES
        jae     .sorted
        mov     eax, [rsi + rcx*4]
        mov     edx, ecx
.inner:
        test    edx, edx
        jz      .place
        cmp     [rsi + rdx*4 - 4], eax
        jbe     .place
        push    rax
        mov     eax, [rsi + rdx*4 - 4]
        mov     [rsi + rdx*4], eax
        pop     rax
        dec     edx
        jmp     .inner
.place:
        mov     [rsi + rdx*4], eax
        inc     ecx
        jmp     .outer
.sorted:
        xor     eax, eax
        mov     ecx, 2
.sum:
        cmp     ecx, T2_CUES - 2
        jae     .mean
        add     eax, [rsi + rcx*4]
        inc     ecx
        jmp     .sum
.mean:
        shr     eax, 4                  ; / 16, integer division
        mov     ecx, [obs_page + OBS_TRIAL_MISSES]
        imul    ecx, ecx, 100
        add     eax, ecx
        ret

; trial2_sitting_done - after block 8: the done note; the fourth done
; sitting's verdict note before the question (so a machine powered off at
; the question holds it); then the question. The sitting stays in mode 5
; until the key. Clobbers registers freely.
trial2_sitting_done:
        lea     rdi, [note_buf]         ; "trial2 sitting n done"
        lea     rsi, [msg_note2_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        lea     rsi, [msg_done_w]
        call    str_copy
        mov     byte [rdi], 0
        call    note_emit
        call    journal_scan2
        cmp     dword [scan2_verdict], 0
        jne     .ask
        cmp     dword [scan2_done], 4
        jb      .ask
        call    trial2_verdict          ; EAX = 1 B or 2 G, RDX = the mean
        mov     [obs_page + OBS_LAYOUT_DEFAULT], rax
        mov     [t2_mean], rdx
        mov     dword [t2_vnow], 1
        mov     dword [t2_verdict], 1
        lea     rdi, [note_buf]         ; "trial2 verdict L mean"
        lea     rsi, [msg_note2_verdict]
        call    str_copy
        mov     rax, [obs_page + OBS_LAYOUT_DEFAULT]
        lea     rsi, [layout_letters]
        mov     al, [rsi + rax]
        stosb
        mov     al, ' '
        stosb
        mov     rax, [t2_mean]
        call    put_sdec
        mov     byte [rdi], 0
        call    note_emit
.ask:
        lea     rsi, [msg_question]     ; before anything else is shown
        call    console_puts
        mov     al, 10
        call    console_putc
        mov     dword [trial_state], TS_QUESTION
        ret

; trial2_verdict - EAX = 1 (B) or 2 (G), RDX = the mean, over done2_blocks:
; S the sum of the sixteen d = score(G) - score(B); B if S > 0, else G (A1);
; the mean S / 16 truncated toward zero. Clobbers RCX, RSI, R8.
trial2_verdict:
        xor     r8, r8
        lea     rsi, [done2_blocks]
        mov     ecx, 4 * 4
.pair:
        mov     eax, [rsi + BLK_MED]                ; the pair's first block
        mov     edx, [rsi + BLK_ENTRY + BLK_MED]    ; and its second
        cmp     byte [rsi + BLK_LAYOUT], 2
        je      .g_first
        xchg    eax, edx
.g_first:                               ; EAX = G's score, EDX = B's
        sub     rax, rdx
        add     r8, rax
        add     rsi, 2 * BLK_ENTRY
        dec     ecx
        jnz     .pair
        mov     rax, r8
        cqo
        mov     rcx, 16
        idiv    rcx                     ; toward zero
        mov     rdx, rax
        mov     eax, 2
        test    r8, r8
        jle     .out
        mov     eax, 1
.out:
        ret

; trial2_answer - EBX = a key at the question: g, b or n (either case) or Esc
; journals "trial2 prefer n x" (Esc: "skip"), then the sitting's end; any
; other key is dropped. Clobbers registers freely.
trial2_answer:
        mov     eax, ebx
        cmp     al, 0x1B
        je      .skip
        or      al, 0x20
        cmp     al, 'g'
        je      .key
        cmp     al, 'b'
        je      .key
        cmp     al, 'n'
        je      .key
        ret
.skip:
        mov     al, 's'
.key:
        mov     [t2_answer], al
        lea     rdi, [note_buf]
        lea     rsi, [msg_note2_prefer]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        mov     al, ' '
        stosb
        mov     al, [t2_answer]
        cmp     al, 's'
        jne     .letter
        lea     rsi, [msg_skip]
        call    str_copy
        jmp     .made
.letter:
        stosb
.made:
        mov     byte [rdi], 0
        call    note_emit
        jmp     trial2_wrapup

; trial2_wrapup - the console lines after the answer: "sitting n done", the
; counts, and at the verdict "verdict L mean" with the four judged tables in
; the app panel; then the flush and the saved line.
trial2_wrapup:
        lea     rdi, [t2_line]
        lea     rsi, [msg_sitting_row]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        lea     rsi, [msg_done_w]
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    console_puts
        mov     al, 10
        call    console_putc
        call    t2_counts_line
        cmp     dword [t2_vnow], 0
        je      trial2_saved
        lea     rdi, [t2_line]
        call    t2_put_verdict
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    console_puts
        mov     al, 10
        call    console_putc
        call    journal_scan2           ; the prefer note is on the disk now
        call    trial2_tables
        jmp     trial2_saved

; trial2_abort - Esc before the question: the aborted note, its line, the
; counts, the flush and the saved line. No table and no score.
trial2_abort:
        mov     eax, [obs_page + OBS_TRIAL_BLOCK]
        cmp     dword [trial_state], TS_REST
        jne     .block
        inc     eax                     ; during a rest: the block that would follow
.block:
        mov     [abort_block], eax
        lea     rdi, [note_buf]         ; "trial2 sitting n aborted b"
        lea     rsi, [msg_note2_sitting]
        call    str_copy
        mov     rax, [obs_page + OBS_TRIAL_SITTING]
        call    put_dec
        lea     rsi, [msg_aborted_w]
        call    str_copy
        mov     eax, [abort_block]
        call    put_dec
        mov     byte [rdi], 0
        call    note_emit
        call    console_note_line       ; "sitting n aborted b"
        call    t2_counts_line
        ; falls through

; trial2_saved - every note of the sitting is written; the disk's cache
; flushed (ATA FLUSH CACHE EXT through the loader's ahci_cmd, which returns
; only on success and halts on a named ERR: line); then the saved line and
; the close.
trial2_saved:
        push    rax
        push    rbx
        push    rdx
        push    rdi
        mov     eax, GATE_FLUSH         ; ring 8d: through the gate, on the old driver's turn
        xor     ebx, ebx
        lea     rdi, [flush_buf]
        call    disk_gate
        pop     rdi
        pop     rdx
        pop     rbx
        pop     rax
        lea     rsi, [msg_saved]
        call    console_puts
        mov     al, 10
        call    console_putc
        jmp     trial_close

; t2_counts_line - "hits h misses m" over blocks 1-8, a console line.
t2_counts_line:
        lea     rdi, [t2_line]
        lea     rsi, [msg_hits_w]
        call    str_copy
        mov     eax, [t2_hits]
        call    put_dec
        lea     rsi, [msg_misses_w]
        call    str_copy
        mov     eax, [t2_misses]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    console_puts
        mov     al, 10
        call    console_putc
        ret

; t2_put_verdict - RDI = destination: "verdict L mean"; RDI advanced.
t2_put_verdict:
        lea     rsi, [msg_verdict_w]
        call    str_copy
        mov     rax, [obs_page + OBS_LAYOUT_DEFAULT]
        lea     rsi, [layout_letters]
        mov     al, [rsi + rax]
        stosb
        mov     al, ' '
        stosb
        mov     rax, [t2_mean]
        call    put_sdec
        ret

; trial2_tables - the app panel at the verdict: the four judged sittings'
; tables stacked from row 0 ("sitting n ORDER", eight "b L 20 m score",
; "done", "prefer x" when there is one), then "verdict L mean". Clobbers
; registers freely.
trial2_tables:
        call    app_clear
        xor     r13d, r13d              ; the panel row
        xor     r14d, r14d              ; the judged sitting
.sitting:
        cmp     r14d, 4
        jae     .verdict
        lea     rdi, [row_buf]
        lea     rsi, [msg_sitting_row]
        call    str_copy
        lea     rdx, [done2_num]
        mov     eax, [rdx + r14*4]
        call    put_dec
        mov     al, ' '
        stosb
        lea     rsi, [msg_order2_even]
        lea     rdx, [done2_par]
        cmp     dword [rdx + r14*4], 0
        je      .ord
        lea     rsi, [msg_order2_odd]
.ord:
        call    str_copy
        mov     byte [rdi], 0
        call    .emit
        xor     r15d, r15d              ; the block
.blk:
        cmp     r15d, TRIAL_BLOCKS
        jae     .rows_done
        lea     rdi, [row_buf]
        lea     eax, [r15 + 1]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, r14d
        imul    eax, eax, TRIAL_BLOCKS * BLK_ENTRY
        mov     ecx, r15d
        imul    ecx, ecx, BLK_ENTRY
        add     eax, ecx
        lea     rsi, [done2_blocks]
        add     rsi, rax
        movzx   eax, byte [rsi + BLK_LAYOUT]
        lea     rdx, [layout_letters]
        mov     al, [rdx + rax]
        stosb
        mov     al, ' '
        stosb
        push    rsi
        mov     eax, T2_CUES
        call    put_dec
        mov     al, ' '
        stosb
        pop     rsi
        push    rsi
        movzx   eax, byte [rsi + BLK_MISSES]
        call    put_dec
        mov     al, ' '
        stosb
        pop     rsi
        mov     eax, [rsi + BLK_MED]
        call    put_dec
        mov     byte [rdi], 0
        call    .emit
        inc     r15d
        jmp     .blk
.rows_done:
        lea     rsi, [msg_done_row]
        call    .emit_rsi
        lea     rdx, [done2_pref]
        movzx   eax, byte [rdx + r14]
        test    al, al
        jz      .next_sitting
        lea     rdi, [row_buf]
        lea     rsi, [msg_prefer_row]
        call    str_copy
        lea     rdx, [done2_pref]
        movzx   eax, byte [rdx + r14]
        cmp     al, 's'
        jne     .letter
        lea     rsi, [msg_skip]
        call    str_copy
        jmp     .pref_done
.letter:
        stosb
.pref_done:
        mov     byte [rdi], 0
        call    .emit
.next_sitting:
        inc     r14d
        jmp     .sitting
.verdict:
        lea     rdi, [row_buf]
        call    t2_put_verdict
        mov     byte [rdi], 0
        call    .emit
        ret
.emit:
        lea     rsi, [row_buf]
.emit_rsi:
        mov     ebx, r13d
        call    panel_line
        inc     r13d
        ret

; journal_scan2 - one walk of the journal from disk: scan2_sittings (the
; trial-two sitting-start notes), scan2_verdict, the first four done
; sittings' numbers, orders, preferences and block records, and scan2_slot,
; the i8042 slot's state as its molt notes give it (PARTS.md, "The states
; and the undo": an install shadow, a take live, a demotion demoted, an undo
; the state it names). Clobbers registers freely.
journal_scan2:
        xor     eax, eax
        mov     [scan2_sittings], eax
        mov     [scan2_verdict], eax
        mov     [scan2_done], eax
        mov     [scan2_slot], eax       ; ST_GENERIC
        mov     [done2_pref], rax
        mov     dword [scan2_cur], -1
        mov     ebx, 1
.note:
        cmp     ebx, [nb_count]
        ja      .walked
        mov     eax, VBLK_T_IN
        lea     rdi, [sector_buf]
        call    disk_rw
        lea     rsi, [sector_buf + NB_TEXT_OFF]
        movzx   ecx, word [sector_buf + 8]
        cmp     ecx, 10
        jb      .next
        cmp     dword [rsi], 'molt'
        je      .molt
        cmp     dword [rsi], 'tria'
        jne     .next
        cmp     word [rsi + 4], 'l2'
        jne     .next
        cmp     byte [rsi + 6], ' '
        jne     .next
        cmp     dword [rsi + 7], 'sitt'
        je      .sitting
        cmp     dword [rsi + 7], 'bloc'
        je      .block
        cmp     dword [rsi + 7], 'pref'
        je      .prefer
        cmp     dword [rsi + 7], 'verd'
        jne     .next
        mov     dword [scan2_verdict], 1
        jmp     .next
.molt:                                  ; "molt i8042 <state word> ..."
        cmp     byte [rsi + 4], ' '
        jne     .next
        cmp     dword [rsi + 5], 'i804'
        jne     .next
        cmp     word [rsi + 9], '2 '
        jne     .next
        add     rsi, 11
        cmp     dword [rsi], 'undo'
        jne     .word
        add     rsi, 5                  ; the state the undo lands in
.word:
        mov     eax, ST_SHADOW
        cmp     dword [rsi], 'shad'
        je      .state
        mov     eax, ST_LIVE
        cmp     dword [rsi], 'live'
        je      .state
        mov     eax, ST_DEMOTED
        cmp     dword [rsi], 'demo'
        je      .state
        mov     eax, ST_GENERIC
        cmp     dword [rsi], 'gene'
        jne     .next                   ; count, disagree: no change
.state:
        mov     [scan2_slot], eax
        jmp     .next
.sitting:                               ; "trial2 sitting n ORDER|done|aborted b"
        add     rsi, 15
        call    parse_dec
        mov     r10d, eax
        inc     rsi
        cmp     dword [rsi], 'done'
        je      .done_note
        cmp     dword [rsi], 'abor'
        je      .aborted
        mov     dword [scan2_par], 1
        cmp     dword [rsi], 'GBBG'
        je      .start
        mov     dword [scan2_par], 0
        cmp     dword [rsi], 'BGGB'
        jne     .next
.start:
        inc     dword [scan2_sittings]
        mov     [scan2_num], r10d
        mov     dword [scan2_cur], -1
        lea     rdi, [cur2_blocks]
        mov     ecx, TRIAL_BLOCKS * BLK_ENTRY / 8
        xor     eax, eax
        rep     stosq
        jmp     .next
.aborted:
        mov     dword [scan2_cur], -1
        jmp     .next
.done_note:
        mov     dword [scan2_cur], -1
        mov     eax, [scan2_done]
        cmp     eax, 4
        jae     .next
        mov     [scan2_cur], eax
        lea     rdx, [done2_num]
        mov     [rdx + rax*4], r10d
        mov     ecx, [scan2_par]
        lea     rdx, [done2_par]
        mov     [rdx + rax*4], ecx
        imul    eax, eax, TRIAL_BLOCKS * BLK_ENTRY
        lea     rdi, [done2_blocks]
        add     rdi, rax
        lea     rsi, [cur2_blocks]
        mov     ecx, TRIAL_BLOCKS * BLK_ENTRY / 8
        rep     movsq
        inc     dword [scan2_done]
        jmp     .next
.prefer:                                ; "trial2 prefer n x": the done sitting just recorded
        cmp     dword [scan2_cur], -1
        je      .next
        add     rsi, 14
        call    parse_dec
        mov     edx, [scan2_cur]
        lea     rdi, [done2_num]
        cmp     eax, [rdi + rdx*4]
        jne     .next
        inc     rsi
        mov     al, [rsi]
        lea     rdi, [done2_pref]
        mov     [rdi + rdx], al
        jmp     .next
.block:                                 ; "trial2 block s b L 20 m score"
        add     rsi, 13
        call    parse_dec               ; s
        inc     rsi
        call    parse_dec               ; b
        mov     r10d, eax
        inc     rsi
        mov     r11d, 2
        cmp     byte [rsi], 'G'
        je      .layout
        mov     r11d, 1
.layout:
        add     rsi, 2
        call    parse_dec               ; hits
        inc     rsi
        call    parse_dec               ; misses
        mov     r12d, eax
        inc     rsi
        call    parse_dec               ; the score
        cmp     r10d, 1
        jb      .next
        cmp     r10d, TRIAL_BLOCKS
        ja      .next
        dec     r10d
        imul    r10d, r10d, BLK_ENTRY
        lea     rdi, [cur2_blocks]
        add     rdi, r10
        mov     [rdi + BLK_MED], eax
        mov     [rdi + BLK_MISSES], r12b
        mov     [rdi + BLK_LAYOUT], r11b
.next:
        inc     ebx
        jmp     .note
.walked:
        ret


; ---------------------------------------------------------------------------
; Ring 8t - trial two at boot (trials/TRIALS2.md, Amendment 1): the replay
; counts a trial2 note and never draws it; after the replay one raw serial
; line names the sitting due, or the verdict and the default; and while the
; trial is in progress the conversation offers the next sitting, and Enter
; on an empty prompt line is "! trial 2".
; ---------------------------------------------------------------------------

; note2_boot_check - sector_buf holds a record (notebook_replay's walk): EAX
; = 1 for a trial2 note, which the replay does not draw, else 0. A sitting-
; start note counts in t2_sittings; a verdict note sets t2_verdict and, as
; the last verdict of either family, layout_default (1 B, 2 G). Preserves
; every other register.
note2_boot_check:
        push    rcx
        push    rdx
        push    rsi
        xor     eax, eax
        movzx   ecx, word [sector_buf + 8]
        cmp     ecx, 7
        jb      .out
        lea     rsi, [sector_buf + NB_TEXT_OFF]
        cmp     dword [rsi], 'tria'
        jne     .out
        cmp     word [rsi + 4], 'l2'
        jne     .out
        cmp     byte [rsi + 6], ' '
        jne     .out
        mov     dword [t2_any], 1
        cmp     ecx, 16                 ; "trial2 verdict L" at the least
        jb      .sitting
        cmp     dword [rsi + 7], 'verd'
        jne     .sitting
        cmp     dword [rsi + 11], 'ict '
        jne     .yes
        mov     dword [t2_verdict], 1
        movzx   eax, byte [rsi + 15]
        mov     [t2_vletter], eax
        mov     edx, 2
        cmp     al, 'G'
        je      .default
        mov     edx, 1
.default:
        mov     [obs_page + OBS_LAYOUT_DEFAULT], rdx
        jmp     .yes
.sitting:
        cmp     ecx, 19                 ; "trial2 sitting n GBBG" at the least
        jb      .yes
        cmp     dword [rsi + 7], 'sitt'
        jne     .yes
        add     rsi, 15
        call    parse_dec               ; n
        inc     rsi
        cmp     dword [rsi], 'GBBG'
        je      .start
        cmp     dword [rsi], 'BGGB'
        jne     .yes
.start:
        inc     dword [t2_sittings]
.yes:
        mov     eax, 1
.out:
        pop     rsi
        pop     rdx
        pop     rcx
        ret

; t2_in_progress - EAX = 1 while trial two is in progress: a trial2 sitting
; note on the notebook and no trial2 verdict note.
t2_in_progress:
        xor     eax, eax
        cmp     dword [t2_sittings], 0
        je      .out
        cmp     dword [t2_verdict], 0
        jne     .out
        mov     eax, 1
.out:
        ret

; t2_boot_lines - after the replay, on a notebook holding a trial2 note: the
; raw line "trial2: due sitting N" and the offer "trial 2 sitting N: press
; Enter to start" while in progress, or "trial2: concluded verdict L default
; L" once concluded. Nothing on any other notebook. Clobbers registers.
t2_boot_lines:
        cmp     dword [t2_any], 0
        je      .ret
        cmp     dword [t2_verdict], 0
        jne     .concluded
        lea     rdi, [t2_line]
        lea     rsi, [msg_due]
        call    str_copy
        mov     eax, [t2_sittings]
        inc     eax
        call    put_dec
        mov     al, 13
        stosb
        mov     al, 10
        stosb
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    serial_raw_puts
        lea     rdi, [t2_line]
        lea     rsi, [msg_offer_a]
        call    str_copy
        mov     eax, [t2_sittings]
        inc     eax
        call    put_dec
        lea     rsi, [msg_offer_b]
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    console_puts
        mov     al, 10
        call    console_putc
        ret
.concluded:
        lea     rdi, [t2_line]
        lea     rsi, [msg_concl]
        call    str_copy
        mov     eax, [t2_vletter]
        stosb
        lea     rsi, [msg_default_w]
        call    str_copy
        mov     rax, [obs_page + OBS_LAYOUT_DEFAULT]
        lea     rsi, [layout_letters]
        mov     al, [rsi + rax]
        stosb
        mov     al, 13
        stosb
        mov     al, 10
        stosb
        mov     byte [rdi], 0
        lea     rsi, [t2_line]
        call    serial_raw_puts
.ret:
        ret

; parse_dec - RSI at a decimal number: EAX = its value, RSI past its digits.
parse_dec:
        xor     eax, eax
.digit:
        movzx   edx, byte [rsi]
        sub     edx, '0'
        cmp     edx, 9
        ja      .out
        imul    eax, eax, 10
        add     eax, edx
        inc     rsi
        jmp     .digit
.out:
        ret

; put_dec - RAX = a value, RDI = a destination: decimal, no leading zeros;
; RDI advanced. Clobbers RAX, RCX, RDX, R8.
put_dec:
        mov     r8d, 10
        xor     ecx, ecx
.div:
        xor     edx, edx
        div     r8
        push    rdx
        inc     ecx
        test    rax, rax
        jnz     .div
.pop:
        pop     rax
        add     al, '0'
        stosb
        dec     ecx
        jnz     .pop
        ret

; str_copy - RSI = a NUL-terminated string: copied to RDI without the NUL;
; RDI advanced. Clobbers RAX, RSI.
str_copy:
        lodsb
        test    al, al
        jz      .done
        stosb
        jmp     str_copy
.done:
        ret

; run_component - the loader (GERMLINE.md, "The entry contract" and "What
; the screen does around a component"). The frame has been received into
; the component region and checked; the blob's first byte is at
; comp_region + COMP_BLOB_OFF. The framebuffer is cleared (the shadow
; kept), the blob is called with RDI = the service table and RSP 16-aligned,
; on the BSP's own stack, interrupts enabled; when it returns the console is
; re-rendered from the shadow. The component may clobber every register but
; RSP, so RSP is kept in memory, not a register. Clobbers registers freely.
run_component:
        call    app_clear
        lea     rdi, [svc_table]
        lea     rax, [comp_region + COMP_BLOB_OFF]
        mov     [saved_rsp], rsp
        and     rsp, -16
        call    rax                     ; the grown code runs here
        mov     rsp, [saved_rsp]
        cld                             ; the contract says clear; be sure
        call    console_redraw
        ret

; svc_draw_text - RDI = row, RSI = column (panel-relative), RDX = the
; bytes, RCX = how many. Each byte into the next cell along the row of the
; app panel, stopping at its right edge; a row outside the panel draws
; nothing; a byte outside 0x20-0x7E draws as a space. Cells only: the glass
; core paints them. Preserves RBX, RBP, RSP, R12-R15 (the service contract).
svc_draw_text:
        push    rbx
        push    r12
        push    r13
        push    r14
        push    r15
        mov     r12, rdi                ; row
        mov     r13, rsi                ; column
        mov     r14, rdx                ; the bytes
        mov     r15, rcx                ; how many
        mov     eax, [app_rows]
        cmp     r12, rax
        jae     .done
.next:
        test    r15, r15
        jz      .done
        mov     eax, [app_cols]
        cmp     r13, rax
        jae     .done                   ; the right edge
        movzx   eax, byte [r14]
        cmp     al, 0x20
        jb      .space
        cmp     al, 0x7E
        jbe     .draw
.space:
        mov     eax, ' '
.draw:
        mov     ebx, r12d
        mov     ecx, r13d
        call    app_put
        inc     r14
        inc     r13
        dec     r15
        jmp     .next
.done:
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbx
        ret

; svc_panel_size - RAX = cols | rows << 32 of the app panel.
svc_panel_size:
        mov     eax, [app_cols]
        mov     edx, [app_rows]
        shl     rdx, 32
        or      rax, rdx
        ret

; svc_fill - RDI = row, RSI = column, RDX = rows, RCX = columns, R8 = the
; colour: 0 the background, 1 the foreground block, anything else the
; background; the rectangle clipped to the panel. Preserves RBX, RBP,
; RSP, R12-R15.
svc_fill:
        push    rbx
        push    r12
        push    r13
        push    r14
        push    r15
        mov     r12, rdi                ; row
        mov     r13, rsi                ; column
        mov     r14, rdx                ; rows
        mov     r15, rcx                ; columns
        mov     eax, ' '
        cmp     r8, 1
        jne     .colour
        mov     eax, CELL_BLOCK
.colour:
        mov     r8d, eax
.row:
        test    r14, r14
        jz      .done
        mov     eax, [app_rows]
        cmp     r12, rax
        jae     .done
        mov     rcx, r13
        mov     rdx, r15
.col:
        test    rdx, rdx
        jz      .next_row
        mov     eax, [app_cols]
        cmp     rcx, rax
        jae     .next_row
        mov     eax, r8d
        mov     ebx, r12d
        call    app_put
        inc     rcx
        dec     rdx
        jmp     .col
.next_row:
        inc     r12
        dec     r14
        jmp     .row
.done:
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbx
        ret

; The working indicator: one cell at column 0 of the fresh line, cycling
; - \ | / every SPIN_TICKS breaths of 200 us (about four times a second),
; erased when the wait ends. Console only.
%define SPIN_TICKS          1250

spinner_start:
        mov     dword [spin_phase], 0
        mov     dword [spin_count], 0
        mov     al, '-'
        call    console_putc
        ret

; spinner_tick - called once per breath by net_breathe. Preserves everything.
spinner_tick:
        push    rax
        push    rbx
        push    rdx
        inc     dword [spin_count]
        cmp     dword [spin_count], SPIN_TICKS
        jb      .done
        mov     dword [spin_count], 0
        mov     eax, [spin_phase]
        inc     eax
        and     eax, 3
        mov     [spin_phase], eax
        lea     rbx, [spin_chars]
        movzx   edx, byte [rbx + rax]
        mov     al, 8                   ; back to column 0 (this blanks it)...
        call    console_putc
        mov     al, dl                  ; ...and draw the next glyph there,
        call    console_putc            ; leaving the cursor at column 1
.done:
        pop     rdx
        pop     rbx
        pop     rax
        ret

; spinner_stop - erase the indicator cell, leaving column 0 blank and the
; cursor on it, ready for the answer. The cursor sits at column 1 (just past
; the glyph), so one backspace blanks column 0 and lands there.
spinner_stop:
        push    rax
        mov     al, 8
        call    console_putc
        pop     rax
        ret

; ---------------------------------------------------------------------------
; The notebook - stage3/NOTEBOOK.md in code. Sector 0 is the header; the
; journal is one note per sector from sector 1; the journal ends at the first
; sector that is not a valid record. The reader here and the checker on the
; host apply the same rule, byte for byte. Only the BSP calls any of this.
; ---------------------------------------------------------------------------

; notebook_replay - draw every note on the console, in order, one per line
; from column 0, text only. Console only: nothing here touches the wire.
; Called once from efi_main after "S7: keyboard ready"; clobbers registers.
notebook_replay:
        mov     ebx, 1
.note:
        cmp     ebx, [nb_count]
        ja      .done
        mov     eax, VBLK_T_IN
        lea     rdi, [sector_buf]
        call    disk_rw
        call    note_verdict_check      ; ring 7d: the last "trial verdict" sets the default
        call    note2_boot_check        ; ring 8t: a trial2 note is counted, never drawn
        test    eax, eax
        jnz     .next
        movzx   ecx, word [sector_buf + 8]
        lea     rsi, [sector_buf + NB_TEXT_OFF]
.char:
        lodsb
        call    console_putc
        dec     ecx
        jnz     .char
        mov     al, 10
        call    console_putc
.next:
        inc     ebx
        jmp     .note
.done:
        cmp     qword [obs_page + OBS_LAYOUT_DEFAULT], 0
        je      .ret
        call    choices_update          ; ring 7d: the row in the verdict's layout
.ret:
        call    t2_boot_lines           ; ring 8t: the boot line and the offer
        ret

; notebook_append - the line buffer becomes the next record on disk, written
; through before this returns; the buffer is emptied. An empty line is not a
; note, and a full journal drops the line and carries on (plan decisions 6
; and 8). Called from the main loop on Enter. Preserves everything.
notebook_append:
        push    rax
        push    rbx
        push    rcx
        push    rsi
        push    rdi
        mov     ecx, [line_len]
        test    ecx, ecx
        jz      .out
        mov     ebx, [nb_next]
        cmp     ebx, [disk_sectors]
        jae     .full

        lea     rdi, [rec_buf]          ; a clean record
        push    rcx
        mov     ecx, 64
        xor     eax, eax
        rep     stosq
        pop     rcx
        mov     dword [rec_buf], 'NOTE'
        mov     eax, [nb_count]
        inc     eax
        mov     [rec_buf + 4], eax      ; sequence
        mov     [rec_buf + 8], cx       ; length
        lea     rsi, [line_buf]
        lea     rdi, [rec_buf + NB_TEXT_OFF]
        rep     movsb

        mov     eax, VBLK_T_OUT
        lea     rdi, [rec_buf]
        call    disk_rw                 ; returns only once the device says OK

        inc     dword [nb_count]
        inc     dword [nb_next]
        mov     eax, [nb_count]
        mov     [obs_page + OBS_NOTES], rax
.full:
        mov     dword [line_len], 0
.out:
        pop     rdi
        pop     rsi
        pop     rcx
        pop     rbx
        pop     rax
        ret

; ---------------------------------------------------------------------------
; The console - the framebuffer as a text screen. Only the BSP ever calls any
; of this: one owner per screen, the same doctrine as serial. 16x16 pixel
; cells (the 8x8 font scaled 2x), COLS = W/16, ROWS = H/16, dark background,
; light glyphs.
;
; The framebuffer is mapped uncached and is WRITE-ONLY here, always: the
; console keeps a text shadow buffer, and anything that needs old pixels
; (scrolling) re-renders from the shadow instead of reading them back.
; ---------------------------------------------------------------------------

%define CHAR_SPACE      0x20

; console_init - measure the cells, clear the screen, replay the boot log.
; Called exactly once, from efi_main; clobbers registers freely.
; glass_init - the four regions from the mode (GLASS.md, "The screen"),
; their surfaces cleared and every row dirty, the descriptors in the obs
; page, the choices row for the prompt. A mode too small is a named error,
; shown once by the boot processor before the halt. Called before
; console_init; clobbers registers freely.
glass_init:
        mov     eax, [fb_width]
        shr     eax, 4                  ; /16: cells across
        mov     [scr_cols], eax
        mov     ecx, [fb_height]
        shr     ecx, 4
        mov     [scr_rows], ecx
        cmp     eax, 8
        jb      .too_small
        cmp     ecx, 8
        jb      .too_small
        cmp     eax, STRIP_CELLS / 2
        ja      .too_small
        mov     edx, eax
        shr     edx, 1                  ; the conversation's columns
        mov     [con_cols], edx
        sub     eax, edx                ; the app panel's
        mov     [app_cols], eax
        sub     ecx, 4                  ; the panels' rows
        mov     [con_rows], ecx
        mov     [app_rows], ecx
        mov     eax, ecx
        mul     dword [con_cols]
        test    edx, edx
        jnz     .too_small
        cmp     eax, PANEL_CELLS
        ja      .too_small
        mov     eax, ecx
        mul     dword [app_cols]
        test    edx, edx
        jnz     .too_small
        cmp     eax, PANEL_CELLS
        ja      .too_small
        cmp     ecx, SURF_ROWS_MAX
        ja      .too_small

        ; The descriptors: strip, choices, conversation, app.
        lea     rbp, [obs_page + OBS_SURF_STRIP]
        lea     rax, [strip_cells]
        lea     rdx, [strip_dirty]
        xor     ecx, ecx                ; row0 0, col0 0
        xor     r8d, r8d
        mov     r9d, 2
        mov     r10d, [scr_cols]
        call    surf_describe
        lea     rbp, [obs_page + OBS_SURF_CHOICES]
        lea     rax, [choices_cells]
        lea     rdx, [choices_dirty]
        mov     ecx, [scr_rows]
        sub     ecx, 2
        xor     r8d, r8d
        mov     r9d, 2
        mov     r10d, [scr_cols]
        call    surf_describe
        lea     rbp, [obs_page + OBS_SURF_CONV]
        lea     rax, [shadow]
        lea     rdx, [conv_dirty]
        mov     ecx, 2
        xor     r8d, r8d
        mov     r9d, [con_rows]
        mov     r10d, [con_cols]
        call    surf_describe
        lea     rbp, [obs_page + OBS_SURF_APP]
        lea     rax, [app_cells]
        lea     rdx, [app_dirty]
        mov     ecx, 2
        mov     r8d, [con_cols]
        mov     r9d, [app_rows]
        mov     r10d, [app_cols]
        call    surf_describe

        lea     rsi, [msg_choices_prompt]
        mov     ecx, msg_choices_prompt_len
        call    choices_set
        ret
.too_small:
        lea     rsi, [err_too_small]
        call    glass_err

; surf_describe - RBP = the descriptor, RAX = cells, RDX = dirty bytes,
; ECX = row0, R8D = col0, R9D = rows, R10D = cols. Fills the descriptor,
; clears the cells to spaces and marks every row dirty.
surf_describe:
        mov     r11, rdx                ; mul below clobbers RDX
        mov     [rbp + SURF_CELLS], rax
        mov     [rbp + SURF_DIRTY], rdx
        mov     [rbp + SURF_ROW0], rcx
        mov     [rbp + SURF_COL0], r8
        mov     [rbp + SURF_ROWS], r9
        mov     [rbp + SURF_COLS], r10
        mov     qword [rbp + SURF_CURSOR], 0
        mov     rdi, rax
        mov     eax, r9d
        mul     r10d
        mov     ecx, eax
        mov     al, ' '
        rep     stosb
        mov     rdi, r11
        mov     ecx, r9d
        mov     al, 1
        rep     stosb
        ret

; surf_dirty_all - RBP = a descriptor: every row dirty. Preserves everything.
surf_dirty_all:
        push    rax
        push    rcx
        push    rdi
        mov     rdi, [rbp + SURF_DIRTY]
        mov     rcx, [rbp + SURF_ROWS]
        mov     al, 1
        rep     stosb
        pop     rdi
        pop     rcx
        pop     rax
        ret

; choices_set - RSI = text, ECX = length: row 0 of the choices surface,
; the rest of the row and row 1 blank, both rows dirty. Preserves
; everything.
choices_set:
        push    rax
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        lea     rdi, [choices_cells]
        mov     edx, [scr_cols]
.cell:
        test    edx, edx
        jz      .filled
        mov     al, ' '
        test    ecx, ecx
        jz      .put
        lodsb
        dec     ecx
.put:
        stosb
        dec     edx
        jmp     .cell
.filled:
        mov     ecx, [scr_cols]
        mov     al, ' '
        rep     stosb                   ; row 1
        mov     word [choices_dirty], 0x0101
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rax
        ret

; app_put - EBX = row, ECX = column (panel-relative), EAX = the cell: into
; the app surface, its row dirty; outside the panel, nothing. Preserves
; everything.
app_put:
        push    rax
        push    rdx
        cmp     ebx, [app_rows]
        jae     .out
        cmp     ecx, [app_cols]
        jae     .out
        push    rax
        mov     eax, ebx
        imul    eax, [app_cols]
        add     eax, ecx
        lea     rdx, [app_cells]
        add     rdx, rax                ; the cell's address, before RAX is the
        pop     rax                     ; character again
        mov     [rdx], al
        lea     rdx, [app_dirty]
        mov     byte [rdx + rbx], 1
.out:
        pop     rdx
        pop     rax
        ret

; app_clear - the app surface blank, every row dirty. Preserves everything.
app_clear:
        push    rax
        push    rcx
        push    rdx                     ; mul clobbers it
        push    rdi
        push    rbp
        lea     rdi, [app_cells]
        mov     eax, [app_rows]
        mul     dword [app_cols]
        mov     ecx, eax
        mov     al, ' '
        rep     stosb
        lea     rbp, [obs_page + OBS_SURF_APP]
        call    surf_dirty_all
        pop     rbp
        pop     rdi
        pop     rdx
        pop     rcx
        pop     rax
        ret

; conv_dirty_row - EBX = a conversation row: dirty. Preserves everything.
conv_dirty_row:
        push    rax
        lea     rax, [conv_dirty]
        mov     byte [rax + rbx], 1
        pop     rax
        ret

; glass_err - RSI = message. Prints "ERR: <msg>", renders the conversation
; surface to the framebuffer once - the one paint the boot processor is
; allowed, on a path where no glass core will ever run - and halts.
glass_err:
        push    rsi
        lea     rsi, [msg_err]
        call    serial_puts
        pop     rsi
        call    serial_puts
        lea     rsi, [msg_crlf]
        call    serial_puts
        call    fb_clear
        lea     rbp, [obs_page + OBS_SURF_CONV]
        cmp     qword [rbp + SURF_CELLS], 0
        je      halt_forever            ; too small to have a surface at all
        call    surf_render
        jmp     halt_forever

; console_init - the conversation panel's shadow and the boot log replay.
; The geometry is glass_init's; nothing is painted - the glass core will.
; Called exactly once, from efi_main; clobbers registers freely.
console_init:
        mov     eax, [con_rows]
        mul     dword [con_cols]        ; EDX:EAX = cols * rows
        test    edx, edx
        jnz     .too_big
        cmp     eax, SHADOW_SIZE
        ja      .too_big

        ; The two console colours, encoded for the mode's pixel order. Format
        ; 1 stores B,G,R in ascending bytes, so 0x00RRGGBB lands as is;
        ; format 0 stores R,G,B, so red and blue swap. The grey foreground is
        ; the same both ways.
        mov     eax, 0x00101018         ; rgb(16,16,24), format 1 encoding
        cmp     dword [fb_format], 0
        jne     .bg_done
        mov     eax, 0x00181010         ; the same colour, format 0 encoding
.bg_done:
        mov     [bg_pix], eax
        mov     dword [fg_pix], 0x00E0E0E0      ; rgb(224,224,224)

        lea     rdi, [shadow]           ; a panel full of spaces
        mov     ecx, SHADOW_SIZE / 4
        mov     eax, CHAR_SPACE * 0x01010101
        rep     stosd

        mov     dword [cur_row], 0
        mov     dword [cur_col], 0
        mov     dword [con_ready], 1

        ; Replay the mirror: the boot log appears on screen byte for byte as
        ; the wire carried it. From here the serial tee draws live as well.
        xor     ebx, ebx
.replay:
        cmp     ebx, [log_len]
        jae     .done
        lea     rsi, [log_buf]
        mov     al, [rsi + rbx]
        call    console_putc
        inc     ebx
        jmp     .replay
.done:
        ret
.too_big:
        lea     rsi, [err_shadow]
        call    serial_err

; fb_clear - the whole framebuffer painted with the background, stride
; padding and any part-cell edge included. The shadow is not touched: the
; loader clears the screen for a component this way and re-renders the
; conversation from the shadow afterwards. Preserves everything.
fb_clear:
        push    rax
        push    rcx
        push    rdx
        push    rdi
        mov     eax, [fb_pps]
        mul     dword [fb_height]       ; EDX:EAX = pixels to paint
        mov     ecx, eax
        mov     rdi, [fb_base]
        mov     eax, [bg_pix]
        rep     stosd
        pop     rdi
        pop     rdx
        pop     rcx
        pop     rax
        ret

; console_redraw - re-render the whole screen from the shadow, row by row,
; cell by cell. The framebuffer is never read. Preserves everything.
console_redraw:
        push    rbp
        lea     rbp, [obs_page + OBS_SURF_CONV]
        call    surf_dirty_all
        pop     rbp
        ret

; console_putc - AL = the byte, drawn at the cursor. Preserves everything.
;
; CR is a no-op (our lines are CRLF and LF does the work), LF is a new line,
; BS steps back and erases one cell, printables draw and advance with wrap.
; Everything else is ignored. Scrolls when the bottom is passed.
console_putc:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        cmp     dword [con_ready], 0
        je      .out
        cmp     al, 13
        je      .out
        cmp     al, 10
        je      .newline
        cmp     al, 8
        je      .backspace
        cmp     al, 0x20
        jb      .out                    ; not printable
        cmp     al, 0x7E
        ja      .out

        movzx   eax, al
        mov     ecx, [cur_row]          ; shadow[row * cols + col] = char
        imul    ecx, [con_cols]
        add     ecx, [cur_col]
        lea     rdx, [shadow]
        mov     [rdx + rcx], al

        mov     ebx, [cur_row]
        call    conv_dirty_row

        inc     dword [cur_col]
        mov     eax, [con_cols]
        cmp     [cur_col], eax
        jb      .out                    ; no wrap; else fall into the new line
.newline:
        mov     dword [cur_col], 0
        inc     dword [cur_row]
        mov     eax, [con_rows]
        cmp     [cur_row], eax
        jb      .out
        call    console_scroll
        dec     dword [cur_row]         ; back onto the (new) last row
.out:
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret
.backspace:
        cmp     dword [cur_col], 0
        je      .out                    ; never off the left edge
        dec     dword [cur_col]
        mov     ecx, [cur_row]
        imul    ecx, [con_cols]
        add     ecx, [cur_col]
        lea     rdx, [shadow]
        mov     byte [rdx + rcx], CHAR_SPACE
        mov     ebx, [cur_row]
        call    conv_dirty_row
        jmp     .out

; draw_glyph - RSI = eight glyph bytes, EBX = cell row, ECX = cell column:
; the cell painted from those bytes exactly as draw_cell paints a font
; glyph. The arrow's painter (ring 6c). Preserves everything.
draw_glyph:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    r8
        push    r9
        push    r10
        mov     dword [cell_inverse], 0 ; the arrow is never inverse, whatever the
        jmp     draw_cell.from_font     ; last cell painted (review, item 13)

; draw_cell - EAX = character, EBX = cell row, ECX = cell column. Preserves
; everything. Each glyph bit becomes a 2x2 block of foreground or background;
; bit 0 of a font byte is the leftmost pixel (see stage2/FONT.md).
draw_cell:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        push    r8
        push    r9
        push    r10

        mov     dword [cell_inverse], 0
        test    al, 0x80                ; ring 7d: an inverse cell (layout B)
        jz      .colours_known
        mov     dword [cell_inverse], 1
        and     eax, 0x7F
.colours_known:
        cmp     al, 0x20
        jb      .special
        cmp     al, 0x7E
        jbe     .glyph
        mov     eax, 0x20               ; not printable: background
        jmp     .glyph
.special:
        cmp     al, CELL_BLOCK
        jne     .blank
        mov     eax, 0x7F               ; a glyph made of foreground below
        jmp     .glyph
.blank:
        mov     eax, 0x20
.glyph:
        and     eax, 0x7F
        lea     rsi, [font8x8]
        lea     rsi, [rsi + rax*8]      ; the glyph's 8 row bytes
        cmp     eax, 0x7F
        jne     .from_font
        lea     rsi, [block_glyph]      ; CELL_BLOCK: every bit set
.from_font:

        mov     r8d, [fb_pps]
        shl     r8d, 2                  ; R8 = stride in bytes

        mov     eax, ebx                ; cell row -> scanline -> byte offset
        shl     eax, 4
        imul    rax, r8
        mov     rdi, [fb_base]
        add     rdi, rax
        mov     eax, ecx                ; cell column -> byte offset
        shl     eax, 6                  ; * 16 pixels * 4 bytes
        add     rdi, rax

        mov     r9d, [fg_pix]
        mov     r10d, [bg_pix]
        cmp     dword [cell_inverse], 0
        je      .plain_colours
        xchg    r9d, r10d               ; the glyph in the background colour on foreground
.plain_colours:

        mov     ecx, 8                  ; the glyph's 8 rows
.frow:
        lodsb
        mov     bl, al
        push    rcx
        push    rdi
        mov     edx, 8                  ; the row's 8 bits, LSB first
.fbit:
        mov     eax, r10d
        test    bl, 1
        jz      .paint
        mov     eax, r9d
.paint:
        mov     [rdi], eax              ; 2x2: two pixels on this scanline
        mov     [rdi + 4], eax
        mov     [rdi + r8], eax         ; and two on the next
        mov     [rdi + r8 + 4], eax
        add     rdi, 8
        shr     bl, 1
        dec     edx
        jnz     .fbit
        pop     rdi
        pop     rcx
        lea     rdi, [rdi + r8*2]       ; down two scanlines
        dec     ecx
        jnz     .frow

        pop     r10
        pop     r9
        pop     r8
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret

; draw_cursor - the solid block at the cursor cell. Preserves everything.
; No blinking: nothing on this machine moves without cause.
draw_cursor:
        push    rax
        push    rbx
        push    rdx
        mov     rdx, [obs_page + OBS_SURF_CONV + SURF_CURSOR]     ; the old word
        mov     eax, [cur_row]
        shl     eax, 16
        or      eax, [cur_col]
        or      eax, 1 << 31
        mov     [obs_page + OBS_SURF_CONV + SURF_CURSOR], rax       ; one store, first
        test    edx, 1 << 31            ; then the row the cursor was on: dirty,
        jz      .was_off                ; after the new word is in place, so the
        mov     ebx, edx                ; glass core can never render the old row
        shr     ebx, 16                 ; with the old word and leave a ghost
        and     ebx, 0x7FFF
        call    conv_dirty_row
.was_off:
        mov     ebx, [cur_row]
        call    conv_dirty_row
        pop     rdx
        pop     rbx
        pop     rax
        ret

; erase_cursor - redraw the cursor cell from the shadow. Preserves everything.
erase_cursor:
        push    rax
        push    rbx
        mov     rax, [obs_page + OBS_SURF_CONV + SURF_CURSOR]
        test    eax, 1 << 31
        jz      .done
        mov     ebx, eax
        shr     ebx, 16
        and     ebx, 0x7FFF
        and     eax, ~(1 << 31)
        mov     [obs_page + OBS_SURF_CONV + SURF_CURSOR], rax
        call    conv_dirty_row
.done:
        pop     rbx
        pop     rax
        ret

; console_scroll - shift the shadow up one text row and re-render the whole
; screen from it. The framebuffer is never read. Preserves everything.
console_scroll:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi

        mov     ecx, [con_rows]
        dec     ecx
        imul    ecx, [con_cols]         ; bytes that move up
        lea     rdi, [shadow]
        lea     rsi, [shadow]
        mov     eax, [con_cols]
        add     rsi, rax
        rep     movsb                   ; forward copy, dest below src: safe

        mov     ecx, [con_cols]         ; blank the new last row
        mov     al, CHAR_SPACE
        rep     stosb

        call    console_redraw          ; re-render: row by row, cell by cell

        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret

; console_prompt - "> " and the cursor, console-only: the serial channel
; carries the nine lines and then the raw echo, never the prompt. Records
; where the typed text begins, so backspace can never eat the prompt.
console_prompt:
        push    rax
        push    rdx
        ; Time-to-done (GLASS.md, "The obs page"): the Enter that led here
        ; to this prompt, last and worst. Nothing at boot's first prompt.
        mov     rdx, [enter_stamp]
        test    rdx, rdx
        jz      .no_tt
        mov     qword [enter_stamp], 0
        push    rdx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        pop     rdx
        sub     rax, rdx
        mov     [obs_page + OBS_TT_LAST], rax
        cmp     rax, [obs_page + OBS_TT_WORST]
        jbe     .no_tt
        mov     [obs_page + OBS_TT_WORST], rax
.no_tt:
        pop     rdx
        mov     al, '>'
        call    console_putc
        mov     al, ' '
        call    console_putc
        mov     eax, [cur_col]
        mov     [prompt_min], eax
        call    draw_cursor
        pop     rax
        ret

; ---------------------------------------------------------------------------
; Waking the other processors.
; ---------------------------------------------------------------------------

; apic_send_ipi - EAX = the ICR low value, R13D = destination APIC ID.
apic_send_ipi:
        push    rax
        push    rcx
        push    rdx
        cmp     dword [apic_x2], 0
        jne     .x2

        ; xAPIC: destination high first, then the low word, which sends it.
        mov     rcx, [apic_mmio]
        mov     edx, r13d
        shl     edx, 24
        mov     [rcx + 0x310], edx
        mov     [rcx + 0x300], eax
.status:
        mov     edx, [rcx + 0x300]
        test    edx, 1 << 12            ; delivery status: still pending?
        jnz     .status
        jmp     .done

.x2:
        ; x2APIC: one 64-bit MSR write, destination in the high half.
        ;
        ; There is deliberately NO delivery-status poll here. In x2APIC mode
        ; bit 12 of the ICR is reserved and the wrmsr is itself the serialising
        ; event, so polling it would spin for ever on a bit that never changes.
        mov     edx, r13d
        mov     ecx, 0x830
        wrmsr
.done:
        pop     rdx
        pop     rcx
        pop     rax
        ret

; setup_trampoline - copy the blob to the page we claimed and fill in the four
; values it cannot know at assembly time.
setup_trampoline:
        lea     rax, [ap_entry]         ; the far pointer is offset32:selector,
        mov     rdx, rax                ; so the entry must live below 4 GB
        shr     rdx, 32
        jz      .entry_ok
        lea     rsi, [err_ap_high]
        call    serial_err
.entry_ok:

        mov     rdi, [tramp_addr]
        lea     rsi, [tramp_start]
        mov     ecx, TR_PAGE_USED
        rep     movsb

        mov     rdi, [tramp_addr]

        lea     rax, [gdt]              ; our GDT, as a 32-bit base
        mov     [gdtr32 + 2], eax
        mov     ax, [gdtr32]
        mov     [rdi + TR_GDTR32], ax
        mov     eax, [gdtr32 + 2]
        mov     [rdi + TR_GDTR32 + 2], eax

        lea     rax, [pml4]
        mov     [rdi + TR_CR3], eax

        mov     rax, [tramp_addr]       ; where the 32-bit stage will live
        add     rax, tramp_pm32 - tramp_start
        mov     [rdi + TR_FPTR_PM32], eax
        mov     word [rdi + TR_FPTR_PM32 + 4], 0x18

        lea     rax, [ap_entry]
        mov     [rdi + TR_FPTR_LONG], eax
        mov     word [rdi + TR_FPTR_LONG + 4], 0x08
        ret

; wake_cores - INIT, then SIPI twice, to every recorded APIC ID but our own.
wake_cores:
        xor     r12d, r12d
.next_core:
        cmp     r12d, [core_count]
        jae     .done
        lea     rax, [apic_ids]
        mov     r13d, [rax + r12*4]
        cmp     r13d, [bsp_apic_id]
        je      .skip

        mov     eax, 0x00004500         ; INIT, assert, edge, no shorthand
        call    apic_send_ipi
        mov     ax, PIT_10MS
        call    pit_wait

        mov     eax, [tramp_addr]       ; SIPI vector is the page number
        shr     eax, 12
        or      eax, 0x00004600
        call    apic_send_ipi
        mov     ax, PIT_200US
        call    pit_wait

        mov     eax, [tramp_addr]       ; the second SIPI, as the manual asks
        shr     eax, 12
        or      eax, 0x00004600
        call    apic_send_ipi
        mov     ax, PIT_200US
        call    pit_wait
.skip:
        inc     r12d
        jmp     .next_core
.done:
        ret

; ---------------------------------------------------------------------------
; ap_entry - where every woken processor arrives, in long mode, on our tables.
;
; No serial. No screen. No firmware. Nothing shared but two locked counters.
; The bands are gone: each core takes its index and a stack of its own - a
; later ring will want both - checks in, and parks.
; ---------------------------------------------------------------------------
ap_entry:
        mov     ax, 0x10
        mov     ds, ax
        mov     es, ax
        mov     ss, ax
        mov     fs, ax
        mov     gs, ax
        cld

        ; The same IDT as the BSP, already built - the BSP ran setup_idt long
        ; before any SIPI went out. A parked core that somehow faults then
        ; halts with a message instead of triple-faulting the whole machine.
        lidt    [idtr]

        mov     eax, 1                  ; needs no stack, so it comes first
        lock xadd [next_index], eax     ; EAX = the index that is now ours

        cmp     eax, MAX_CORES
        jae     .park                   ; more cores than stacks: park quietly

        mov     ecx, eax
        imul    rcx, rcx, AP_STACK_SIZE
        lea     rsp, [ap_stacks_top]
        sub     rsp, rcx

        lock inc dword [checkin]
        cmp     eax, 1                  ; the first application processor
        je      glass_main              ; owns the screen (GLASS.md)
.park:
        cli
.hang:  hlt
        jmp     .hang

; ---------------------------------------------------------------------------
; The glass core (GLASS.md, "Surfaces and the glass core"). Runs on the
; first application processor, interrupts off, on its own stack, for ever:
; records its APIC id, signals ready, waits to be started, then paints
; every dirty row of every surface into the framebuffer, draws the strip
; from the obs page, times itself, and paces at sixty frames a second. The
; only code that writes pixels after boot.
; ---------------------------------------------------------------------------
glass_main:
        cmp     dword [apic_x2], 0
        jne     .x2
        mov     rax, [apic_mmio]
        mov     eax, [rax + 0x20]
        shr     eax, 24
        jmp     .have_id
.x2:
        mov     ecx, 0x802              ; IA32_X2APIC_APICID
        rdmsr
.have_id:
        mov     [obs_page + OBS_GLASS_APIC], rax
        mov     dword [glass_ready], 1
.wait_go:
        pause
        cmp     dword [glass_go], 0
        je      .wait_go
        call    fb_clear                ; the first and only whole-screen paint
.frame:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r15, rax                ; t0
        mov     [obs_page + OBS_NOW], rax
        mov     r14, [obs_page + OBS_ECHO_PENDING]      ; snapshot, before the copy
        mov     rax, [obs_page + OBS_PTR_PENDING]       ; and the pointer's (ring 6c)
        mov     [ptr_pend_snap], rax
        mov     rax, [obs_page + OBS_CUE_PENDING]       ; and the cue's (ring 7d)
        mov     [cue_pend_snap], rax
        lea     rbp, [obs_page + OBS_SURF_CHOICES]
        call    surf_render
        lea     rbp, [obs_page + OBS_SURF_CONV]
        call    surf_render
        lea     rbp, [obs_page + OBS_SURF_APP]
        call    surf_render
        call    strip_format            ; the strip, from the page, every frame
        lea     rbp, [obs_page + OBS_SURF_STRIP]
        call    surf_render
        call    cursor_draw             ; step 3b: the arrow, last of all (ring 6c)
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rbx, rax                ; the frame's end
        sub     rax, r15
        mov     [obs_page + OBS_FRAME_LAST], rax
        cmp     rax, [obs_page + OBS_FRAME_WORST]
        jbe     .no_worst
        mov     [obs_page + OBS_FRAME_WORST], rax
.no_worst:
        inc     qword [obs_page + OBS_FRAMES]
        test    r14, r14
        jz      .pace
        mov     rax, rbx                ; input-to-photon: the key's stamp to
        sub     rax, [obs_page + OBS_ECHO_STAMP]        ; the end of this copy
        mov     [obs_page + OBS_PHOTON_LAST], rax
        cmp     rax, [obs_page + OBS_PHOTON_WORST]
        jbe     .photon_done
        mov     [obs_page + OBS_PHOTON_WORST], rax
.photon_done:
        mov     qword [obs_page + OBS_ECHO_PENDING], 0
.pace:
        cmp     qword [cue_pend_snap], 0        ; every frame, whatever else is pending
        je      .cue_done
        mov     [obs_page + OBS_CUE_STAMP], rbx         ; the cue: the end of the frame that
        mov     qword [obs_page + OBS_CUE_PENDING], 0   ; painted it (TRIALS.md, "The cue")
.cue_done:
        cmp     qword [ptr_pend_snap], 0
        je      .paced
        mov     rax, rbx                ; pointer input-to-photon: the packet's
        sub     rax, [obs_page + OBS_PTR_STAMP]         ; first byte to this copy's end
        mov     [obs_page + OBS_POINTER_LAST], rax
        cmp     rax, [obs_page + OBS_POINTER_WORST]
        jbe     .ptr_done
        mov     [obs_page + OBS_POINTER_WORST], rax
.ptr_done:
        mov     qword [obs_page + OBS_PTR_PENDING], 0
.paced:
        pause
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, r15
        cmp     rax, [frame_ticks]
        jb      .paced
        jmp     .frame

; cursor_draw - the arrow, the last thing painted in every frame (GLASS.md,
; "The cursor"): nothing until the first packet; then, if the cell has
; changed since the arrow was last drawn, the old cell repainted from its
; surface, and the arrow painted at the page's cell - every frame, since a
; dirty row may just have repainted its cell. Clobbers registers freely.
cursor_draw:
        cmp     qword [obs_page + OBS_PACKETS], 0
        je      .ret
        mov     rax, [obs_page + OBS_PTR_CELL]
        cmp     dword [arrow_on], 0
        je      .draw
        cmp     rax, [arrow_cell]
        je      .draw
        mov     rdx, [arrow_cell]       ; the cell the arrow is leaving
        mov     ebx, edx
        shr     ebx, 16
        and     ebx, 0xFFFF
        movzx   ecx, dx
        push    rax
        call    cell_repaint
        pop     rax
.draw:
        mov     [arrow_cell], rax
        mov     dword [arrow_on], 1
        mov     ebx, eax
        shr     ebx, 16
        and     ebx, 0xFFFF
        movzx   ecx, ax
        lea     rsi, [arrow_glyph]
        call    draw_glyph
.ret:
        ret

; cell_repaint - EBX = a screen row, ECX = a screen column: the cell painted
; from the surface that owns it - the first of the four descriptors in the
; obs page whose bounds contain it - with the conversation's block cursor
; overlaid when it sits there. Clobbers RAX, RDX, RSI, RDI, R8.
cell_repaint:
        lea     rsi, [obs_page + OBS_SURF_STRIP]
        mov     r8d, 4
.surface:
        mov     rax, rbx
        sub     rax, [rsi + SURF_ROW0]
        js      .next
        cmp     rax, [rsi + SURF_ROWS]
        jae     .next
        mov     rdx, rcx
        sub     rdx, [rsi + SURF_COL0]
        js      .next
        cmp     rdx, [rsi + SURF_COLS]
        jae     .next
        ; RAX = the row, RDX = the column, relative to the surface.
        mov     rdi, [rsi + SURF_CURSOR]
        test    edi, 1 << 31
        jz      .no_cursor
        push    rdi
        shr     edi, 16
        and     edi, 0x7FFF
        cmp     rdi, rax
        pop     rdi
        jne     .no_cursor
        movzx   edi, di
        cmp     rdi, rdx
        jne     .no_cursor
        mov     eax, CELL_BLOCK
        jmp     .paint
.no_cursor:
        imul    rax, [rsi + SURF_COLS]
        add     rax, rdx
        mov     rdi, [rsi + SURF_CELLS]
        movzx   eax, byte [rdi + rax]
.paint:
        call    draw_cell
        ret
.next:
        add     rsi, 64
        dec     r8d
        jnz     .surface
        ret

; surf_render - RBP = a surface descriptor in the obs page. Every dirty row:
; the flag exchanged to zero, then its cells painted at the region's place,
; the cursor's block overlaid on its cell. Clobbers registers freely
; (the glass core owns them all).
surf_render:
        xor     r12d, r12d              ; row
.row:
        cmp     r12, [rbp + SURF_ROWS]
        jae     .done
        mov     rdx, [rbp + SURF_DIRTY]
        xor     eax, eax
        xchg    al, [rdx + r12]         ; take the flag; a later store sets it again
        test    al, al
        jz      .next_row
        mov     r8, [rbp + SURF_CURSOR]
        xor     r13d, r13d              ; column
.col:
        cmp     r13, [rbp + SURF_COLS]
        jae     .next_row
        mov     rax, r12
        imul    rax, [rbp + SURF_COLS]
        add     rax, r13
        mov     rdx, [rbp + SURF_CELLS]
        movzx   eax, byte [rdx + rax]
        test    r8d, 1 << 31            ; the cursor, on and on this cell?
        jz      .plain
        mov     edx, r8d
        shr     edx, 16
        and     edx, 0x7FFF
        cmp     rdx, r12
        jne     .plain
        movzx   edx, r8w
        cmp     rdx, r13
        jne     .plain
        mov     eax, CELL_BLOCK
.plain:
        mov     rbx, [rbp + SURF_ROW0]
        add     rbx, r12
        mov     rcx, [rbp + SURF_COL0]
        add     rcx, r13
        call    draw_cell
        inc     r13
        jmp     .col
.next_row:
        inc     r12
        jmp     .row
.done:
        ret

; strip_format - the two strip rows from the obs page into the strip
; surface (GLASS.md, "The obs strip"), both rows dirty. Every number is
; counted or stamped by the guest; grows served is the one taken from the
; broker's source byte.
strip_format:
        ; Row 0.
        lea     rdi, [strip_line]
        lea     rsi, [strip_tmpl0]
        mov     ecx, STRIP_LEN
        rep     movsb
        mov     rax, [obs_page + OBS_NOW]
        sub     rax, [obs_page + OBS_TSC_BOOT]
        xor     edx, edx
        div     qword [tsc_per_ms]
        xor     edx, edx
        mov     ecx, 1000
        div     rcx                     ; seconds since boot
        lea     rdi, [strip_line + STRIP0_UP]
        mov     ecx, 6
        call    put_num
        mov     rax, [obs_page + OBS_GLASS_APIC]
        lea     rdi, [strip_line + STRIP0_CORE]
        mov     ecx, 2
        call    put_num
        mov     rax, [obs_page + OBS_FRAMES]
        lea     rdi, [strip_line + STRIP0_FR]
        mov     ecx, 6
        call    put_num
        mov     rax, [obs_page + OBS_FRAME_LAST]
        lea     rdi, [strip_line + STRIP0_FL]
        call    put_ms
        mov     rax, [obs_page + OBS_FRAME_WORST]
        lea     rdi, [strip_line + STRIP0_FW]
        call    put_ms
        mov     rax, [obs_page + OBS_PHOTON_LAST]
        lea     rdi, [strip_line + STRIP0_PL]
        call    put_ms
        mov     rax, [obs_page + OBS_PHOTON_WORST]
        lea     rdi, [strip_line + STRIP0_PW]
        call    put_ms
        mov     rax, [obs_page + OBS_KEYS]
        lea     rdi, [strip_line + STRIP0_K]
        mov     ecx, 4
        call    put_num
        mov     rax, [obs_page + OBS_KEYS_HW]
        lea     rdi, [strip_line + STRIP0_HW]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_ERRORS]
        lea     rdi, [strip_line + STRIP0_ERR]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_STEP_LAST]
        lea     rdi, [strip_line + STRIP0_SL]
        call    put_ms
        mov     rax, [obs_page + OBS_STEP_WORST]
        lea     rdi, [strip_line + STRIP0_SW]
        call    put_ms
        mov     dword [strip_line_len], STRIP_LEN
        cmp     qword [obs_page + OBS_PACKETS], 0
        je      .row0_done
        ; The third field (ring 6c): " pt LL.L/WW.W pk NNNN cl NNN" from
        ; column 87, the pointer's photon, the packets and the clicks.
        lea     rdi, [strip_line + STRIP_LEN]
        lea     rsi, [strip_tmpl_pt]
        mov     ecx, STRIP_PT_LEN
        rep     movsb
        mov     rax, [obs_page + OBS_POINTER_LAST]
        lea     rdi, [strip_line + STRIP0_PT]
        call    put_ms
        mov     rax, [obs_page + OBS_POINTER_WORST]
        lea     rdi, [strip_line + STRIP0_PTW]
        call    put_ms
        mov     rax, [obs_page + OBS_PACKETS]
        lea     rdi, [strip_line + STRIP0_PK]
        mov     ecx, 4
        call    put_num
        mov     rax, [obs_page + OBS_CLICKS]
        lea     rdi, [strip_line + STRIP0_CL]
        mov     ecx, 3
        call    put_num
        mov     dword [strip_line_len], STRIP_LEN + STRIP_PT_LEN
.row0_done:
        xor     ebx, ebx
        call    strip_put_row

        ; Row 1.
        lea     rdi, [strip_line]
        lea     rsi, [strip_tmpl1]
        mov     ecx, STRIP_LEN
        rep     movsb
        mov     dword [strip_line_len], STRIP_LEN
        ; The mode word, in its 18-column field.
        lea     rdi, [strip_line + STRIP1_MODE]
        mov     rax, [obs_page + OBS_MODE]
        cmp     rax, MODE_TRIAL
        je      .mode_trial
        ja      .mode_unknown
        lea     rsi, [mode_words]
        imul    eax, eax, 11
        add     rsi, rax                ; each word padded to 11 bytes
        mov     ecx, 11
        rep     movsb
        cmp     qword [obs_page + OBS_MODE], MODE_RUNNING
        jne     .mode_done
        lea     rdi, [strip_line + STRIP1_MODE + 8]     ; after "running "
        lea     rsi, [obs_page + OBS_NAME]
        mov     ecx, 10                 ; the name cut to ten characters
.name:
        lodsb
        test    al, al
        jz      .mode_done
        stosb
        dec     ecx
        jnz     .name
        jmp     .mode_done
.mode_trial:                            ; "trial A 3/8" (TRIALS.md, "The strip")
        cmp     qword [obs_page + OBS_TRIAL_NUMBER], 2
        je      .mode_trial2
        lea     rsi, [msg_trial_prefix]
        mov     ecx, 6
        rep     movsb
        mov     al, 'A'
        add     al, [obs_page + OBS_TRIAL_LAYOUT]
        stosb
        mov     al, ' '
        stosb
        mov     al, '0'
        add     al, [obs_page + OBS_TRIAL_BLOCK]
        stosb
        mov     al, '/'
        stosb
        mov     al, '0' + TRIAL_BLOCKS
        stosb
        jmp     .mode_done
.mode_trial2:                           ; ring 8t: "trial2 G 3/8" (TRIALS2.md, "The strip")
        lea     rsi, [msg_trial2_mode]
        mov     ecx, 7
        rep     movsb
        mov     rax, [obs_page + OBS_TRIAL_LAYOUT]
        lea     rsi, [layout_letters]
        mov     al, [rsi + rax]
        stosb
        mov     al, ' '
        stosb
        mov     al, '0'
        add     al, [obs_page + OBS_TRIAL_BLOCK]
        stosb
        mov     al, '/'
        stosb
        mov     al, '0' + TRIAL_BLOCKS
        stosb
        jmp     .mode_done
.mode_unknown:
        mov     byte [rdi], '?'
.mode_done:
        ; Ring 9b (HANDS.md 6.6): for 3,000 ms after an answer of the hands' own,
        ; never in a sitting, "claude " in columns 0-6 and the mode field's first
        ; 11 columns in 7-17.
        cmp     dword [trial_active], 0
        jne     .word_done
        mov     rax, [obs_page + OBS_NOW]
        cmp     rax, [hand_word_until]
        jae     .word_done
        mov     rax, [strip_line]       ; the field's columns 0-7
        mov     edx, [strip_line + 7]   ; and 7-10
        mov     [strip_line + 7], rax
        mov     [strip_line + 14], edx
        mov     dword [strip_line], 'clau'
        mov     word [strip_line + 4], 'de'
        mov     byte [strip_line + 6], ' '
.word_done:
        mov     rax, [obs_page + OBS_QUESTIONS]
        lea     rdi, [strip_line + STRIP1_Q]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_NOTES]
        lea     rdi, [strip_line + STRIP1_N]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_GROWS_GEN]
        lea     rdi, [strip_line + STRIP1_GG]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_GROWS_SERVED]
        lea     rdi, [strip_line + STRIP1_GS]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_DISK_REQS]
        lea     rdi, [strip_line + STRIP1_DR]
        mov     ecx, 4
        call    put_num
        mov     rax, [obs_page + OBS_DISK_WAIT]
        xor     edx, edx
        div     qword [tsc_per_ms]
        lea     rdi, [strip_line + STRIP1_DW]
        mov     ecx, 6
        call    put_num
        mov     rax, [obs_page + OBS_WIRE_CONNS]
        lea     rdi, [strip_line + STRIP1_WC]
        mov     ecx, 3
        call    put_num
        mov     rax, [obs_page + OBS_WIRE_WAIT]
        xor     edx, edx
        div     qword [tsc_per_ms]
        lea     rdi, [strip_line + STRIP1_WW]
        mov     ecx, 6
        call    put_num
        mov     rax, [obs_page + OBS_BYTES_IN]
        lea     rdi, [strip_line + STRIP1_IN]
        mov     ecx, 6
        call    put_num
        mov     rax, [obs_page + OBS_BYTES_OUT]
        lea     rdi, [strip_line + STRIP1_OUT]
        mov     ecx, 6
        call    put_num
        mov     ebx, 1
        call    strip_put_row
        ret

; strip_put_row - EBX = 0 or 1: strip_line_len bytes of strip_line into
; that row of the strip
; surface, cut at the screen's width, padded with spaces, the row dirty.
strip_put_row:
        lea     rdi, [strip_cells]
        mov     eax, ebx
        imul    eax, [scr_cols]
        add     rdi, rax
        lea     rsi, [strip_line]
        mov     ecx, [scr_cols]
        mov     edx, [strip_line_len]   ; 87, or 115 with the pointer's field
.cell:
        test    ecx, ecx
        jz      .filled
        mov     al, ' '
        test    edx, edx
        jz      .put
        lodsb
        dec     edx
.put:
        stosb
        dec     ecx
        jmp     .cell
.filled:
        lea     rax, [strip_dirty]      ; lea first: [label + reg] cannot be
        mov     byte [rax + rbx], 1     ; RIP-relative, and an absolute is the RVA
        ret

; put_num - RDI = destination, RAX = value, ECX = width. The value as
; exactly width decimal digits, zero padded, all nines if it does not fit.
; Clobbers RAX, RCX, RDX, R8, R9.
put_num:
        mov     r8d, ecx
        mov     r9, 1                   ; 10^width
.pow:
        imul    r9, r9, 10
        dec     ecx
        jnz     .pow
        cmp     rax, r9
        jb      .fits
        mov     ecx, r8d
.nines:
        mov     byte [rdi + rcx - 1], '9'
        dec     ecx
        jnz     .nines
        ret
.fits:
        mov     ecx, r8d
        mov     r9d, 10
.digit:
        xor     edx, edx
        div     r9
        add     dl, '0'
        mov     [rdi + rcx - 1], dl
        dec     ecx
        jnz     .digit
        ret

; put_ms - RDI = destination, RAX = ticks: milliseconds to one decimal,
; "%02d.%d", capped at 99.9. Clobbers RAX, RCX, RDX, R8, R9.
put_ms:
        imul    rax, rax, 10
        xor     edx, edx
        div     qword [tsc_per_ms]      ; tenths of a millisecond
        cmp     rax, 999
        jbe     .capped
        mov     eax, 999
.capped:
        xor     edx, edx
        mov     ecx, 10
        div     rcx                     ; RAX = whole ms, RDX = the tenth
        push    rdx
        mov     ecx, 2
        call    put_num
        mov     byte [rdi + 2], '.'
        pop     rax
        add     rdi, 3
        mov     ecx, 1
        call    put_num
        ret

; ---------------------------------------------------------------------------
; ACPI and the local APIC.
; ---------------------------------------------------------------------------

; apic_probe - work out how this processor's local APIC is addressed, enable
; it, and return the BSP's own APIC ID in EAX.
;
; Both addressing modes are supported because we cannot assume which one the
; firmware left us in, and guessing wrong is a silent hang rather than an error.
apic_probe:
        mov     ecx, 0x1B               ; IA32_APIC_BASE
        rdmsr
        mov     r8d, edx
        shl     r8, 32
        or      r8, rax
        mov     [apic_base_msr], r8

        xor     ecx, ecx
        test    r8d, 1 << 10            ; bit 10: x2APIC mode enabled
        setnz   cl
        mov     [apic_x2], ecx

        mov     rax, r8
        mov     rdx, 0x000FFFFFFFFFF000 ; the base address field, bits 12..51
        and     rax, rdx
        mov     [apic_mmio], rax

        test    ecx, ecx
        jnz     .x2

        ; xAPIC: memory mapped, and the identity map already covers it.
        mov     r9, rax
        mov     eax, [r9 + 0xF0]        ; spurious interrupt vector register
        or      eax, 0x100              ; APIC software enable
        mov     [r9 + 0xF0], eax
        mov     eax, [r9 + 0x20]        ; APIC ID register
        shr     eax, 24
        ret
.x2:
        mov     ecx, 0x80F              ; IA32_X2APIC_SIVR
        rdmsr
        or      eax, 0x100
        wrmsr
        mov     ecx, 0x802              ; IA32_X2APIC_APICID
        rdmsr
        ret

; find_rsdp - the ACPI 2.0 RSDP from the EFI configuration table, or 0.
find_rsdp:
        mov     rax, [system_table]
        mov     rcx, [rax + 0x68]       ; NumberOfTableEntries
        mov     rdx, [rax + 0x70]       ; ConfigurationTable
        lea     rsi, [acpi_guid]
        mov     r8, [rsi]
        mov     r9, [rsi + 8]
.next:
        test    rcx, rcx
        jz      .none
        cmp     [rdx], r8               ; a GUID is 16 bytes: two compares
        jne     .step
        cmp     [rdx + 8], r9
        jne     .step
        mov     rax, [rdx + 16]         ; VendorTable is the RSDP
        ret
.step:
        add     rdx, 24                 ; GUID + pointer
        dec     rcx
        jmp     .next
.none:
        xor     eax, eax
        ret

; find_madt - RAX = RSDP in; the MADT ("APIC" table) or 0 out.
find_madt:
        mov     rax, [rax + 24]         ; XsdtAddress
        test    rax, rax
        jz      .none
        mov     rbx, rax
        mov     ecx, [rbx + 4]          ; Length
        cmp     ecx, 36
        jbe     .none
        sub     ecx, 36                 ; the fixed header
        shr     ecx, 3                  ; ... leaves 8-byte pointers
        lea     rdx, [rbx + 36]
.next:
        test    ecx, ecx
        jz      .none
        mov     rax, [rdx]
        test    rax, rax
        jz      .step
        cmp     dword [rax], 'APIC'
        je      .found
.step:
        add     rdx, 8
        dec     ecx
        jmp     .next
.none:
        xor     eax, eax
.found:
        ret

; ============================================================================
; The molt, the seed's half (ring 8a item 15; stage8/PARTS.md): the
; notebook's machine writer, ABI 3's services and upcalls, the stubs that
; feed the raw ring, the polling main loop with a part loaded, shadow's
; comparison and its counts, and the four words. The loader's half - the
; scan, the known answer, the door, check_part and part_call - is in
; stage8/loader.asm. Everything a part is given, and everything its upcalls
; write, is here in the seed's BSS, never in LOADER_STATE.
; ============================================================================

; nb_write - RSI = a note's text, ECX = its length (1..500): the next
; record on the notebook, written through (NOTEBOOK.md's record; the line
; buffer untouched, so a note the machine writes never takes a line being
; typed). A full journal drops it. Preserves everything.
nb_write:
        SAVE_ALL
        test    ecx, ecx
        jz      .out
        mov     ebx, [nb_next]
        cmp     ebx, [disk_sectors]
        jae     .out
        push    rcx
        push    rsi
        lea     rdi, [rec_buf]
        mov     ecx, 64
        xor     eax, eax
        rep     stosq
        pop     rsi
        pop     rcx
        mov     dword [rec_buf], 'NOTE'
        mov     eax, [nb_count]
        inc     eax
        mov     [rec_buf + 4], eax
        mov     [rec_buf + 8], cx
        lea     rdi, [rec_buf + NB_TEXT_OFF]
        rep     movsb
        mov     eax, VBLK_T_OUT
        lea     rdi, [rec_buf]
        call    disk_rw
        inc     dword [nb_count]
        inc     dword [nb_next]
        mov     eax, [nb_count]
        mov     [obs_page + OBS_NOTES], rax
.out:
        RESTORE_ALL
        ret

; molt_note - RSI = a NUL-terminated molt note: journaled, then its mirror
; on the UART raw, "molt:" and the note from its fifth byte (PARTS.md, "The
; notes"). Preserves everything.
molt_note:
        SAVE_ALL
        mov     rdi, rsi
        xor     ecx, ecx
.len:   cmp     byte [rdi + rcx], 0
        je      .have
        inc     ecx
        jmp     .len
.have:
        call    nb_write
        lea     rdi, [mirror_buf]
        mov     dword [rdi], 'molt'
        mov     byte [rdi + 4], ':'
        add     rdi, 5
        add     rsi, 4
        call    str_copy
        mov     byte [rdi], 13
        mov     byte [rdi + 1], 10
        mov     byte [rdi + 2], 0
        lea     rsi, [mirror_buf]
        call    serial_raw_puts
        RESTORE_ALL
        ret

; pointer_centre - mouse_init's first lines: the pointer at the screen's
; centre. With a part live the seed centres it itself before the part's
; init, since mouse_init does not run.
pointer_centre:
        mov     eax, [fb_width]
        shr     eax, 1
        mov     [obs_page + OBS_PTR_X], rax
        mov     edx, [fb_height]
        shr     edx, 1
        mov     [obs_page + OBS_PTR_Y], rdx
        shr     rdx, 4
        shl     rdx, 16
        shr     rax, 4
        or      rdx, rax
        mov     [obs_page + OBS_PTR_CELL], rdx
        ret

; ------------------------------------------------------ ABI 3's tables --

; svc3_fill - the live and shadow tables, from RIP-relative leas.
svc3_fill:
        lea     rdi, [svc3_live]
        mov     dword [rdi], PART_ABI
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
        lea     rax, [up_key_live]
        mov     [rdi + 64], rax
        lea     rax, [up_mouse_live]
        mov     [rdi + 72], rax
        lea     rdi, [svc3_shadow]
        mov     dword [rdi], PART_ABI
        mov     dword [rdi + 4], 80
        lea     rax, [svc_pci_read32]
        mov     [rdi + 8], rax
        lea     rax, [svc_nop]
        mov     [rdi + 16], rax
        mov     [rdi + 24], rax
        mov     [rdi + 32], rax
        mov     [rdi + 48], rax
        mov     [rdi + 56], rax
        lea     rax, [svc_ticks_ms]
        mov     [rdi + 40], rax
        lea     rax, [up_key_shadow]
        mov     [rdi + 64], rax
        lea     rax, [up_mouse_shadow]
        mov     [rdi + 72], rax
        ; ring 8d: the disk slot's table (PARTS.md, "ABI 3's service table,
        ; for the disk slot"): the same services, its own pool, pci_write32
        ; refusing everything in shadow, serial_line capped at 8 lines a boot,
        ; the sector count at 64 and zero at 72; one table, shadow and live
        lea     rdi, [svc3_disk]
        mov     dword [rdi], PART_ABI
        mov     dword [rdi + 4], 80
        lea     rax, [svc_pci_read32]
        mov     [rdi + 8], rax
        lea     rax, [svc_pci_write32_disk]
        mov     [rdi + 16], rax
        lea     rax, [svc_map_mmio]
        mov     [rdi + 24], rax
        lea     rax, [svc_dma_pages_disk]
        mov     [rdi + 32], rax
        lea     rax, [svc_ticks_ms]
        mov     [rdi + 40], rax
        lea     rax, [svc_pit_wait]
        mov     [rdi + 48], rax
        lea     rax, [svc_serial_line_disk]
        mov     [rdi + 56], rax
        mov     eax, [ahci_sectors]
        mov     [rdi + 64], rax
        mov     qword [rdi + 72], 0
        ret

; svc_pci_write32_disk - the disk table's: in shadow everything refused (0),
; live as ABI 3's.
svc_pci_write32_disk:
        cmp     dword [disk_state], ST_LIVE
        je      svc_pci_write32
        xor     eax, eax
        ret

; svc_dma_pages_disk - dma_pages(count) from the disk slot's own 16 pages.
svc_dma_pages_disk:
        test    edi, edi
        jz      .none
        cmp     edi, DMA_POOL_PAGES
        ja      .none
        mov     eax, [dma_used_disk]
        add     eax, edi
        cmp     eax, DMA_POOL_PAGES
        ja      .none
        push    rdi
        mov     eax, [dma_used_disk]
        shl     eax, 12
        lea     rdx, [dma_pool_disk]
        add     rdx, rax
        push    rdx
        mov     ecx, edi
        shl     ecx, 9
        mov     rdi, rdx
        xor     eax, eax
        rep     stosq
        pop     rax
        pop     rdi
        add     [dma_used_disk], edi
        ret
.none:  xor     eax, eax
        ret

; svc_serial_line_disk - serial_line(ptr, len), at most SERIAL_CAP_DISK lines
; a boot; later calls write nothing and answer 0.
svc_serial_line_disk:
        cmp     dword [serial_lines_disk], SERIAL_CAP_DISK
        jae     .capped
        inc     dword [serial_lines_disk]
        jmp     svc_serial_line
.capped:
        xor     eax, eax
        ret

svc_nop:
        xor     eax, eax
        ret

; pci_read32(bdf, reg)
svc_pci_read32:
        push    rbx
        mov     ebx, edi
        and     ebx, 0x00FFFF00
        mov     ecx, esi
        and     ecx, 0xFC
        call    pci_cfg_read32
        pop     rbx
        ret

; pci_write32(bdf, reg, value): 1 written, 0 refused (the LPC bridge)
svc_pci_write32:
        push    rbx
        mov     ebx, edi
        and     ebx, 0x00FFFF00
        cmp     ebx, LPC_BDF
        je      .refuse
        mov     ecx, esi
        and     ecx, 0xFC
        mov     eax, edx
        call    pci_cfg_write32
        mov     eax, 1
        pop     rbx
        ret
.refuse:
        xor     eax, eax
        pop     rbx
        ret

; map_mmio(phys, bytes): the 2 MB pages mapped uncached, the address; 0
; for a range whose pages overlap RAM (the kept UEFI map, every type but
; 11 and 12) or the RCBA window.
svc_map_mmio:
        push    rbx
        push    r12
        push    r13
        mov     r12, rdi                ; the first page
        and     r12, -0x200000
        test    rsi, rsi
        jnz     .len
        mov     esi, 1
.len:   lea     r13, [rdi + rsi - 1]
        cmp     r13, rdi
        jb      .refuse                 ; wrapped
        or      r13, 0x1FFFFF           ; the last page's last byte
        lea     rsi, [map_buf]
        mov     rcx, rsi
        add     rcx, [map_size]
.desc:  cmp     rsi, rcx
        jae     .rcba
        mov     eax, [rsi]
        cmp     eax, 11
        je      .next
        cmp     eax, 12
        je      .next
        mov     rax, [rsi + 8]          ; PhysicalStart
        mov     rdx, [rsi + 24]         ; NumberOfPages
        shl     rdx, 12
        add     rdx, rax                ; its end
        cmp     rax, r13
        ja      .next
        cmp     rdx, r12
        ja      .refuse
.next:  add     rsi, [desc_size]
        jmp     .desc
.rcba:  call    lpc_rcba
        test    eax, eax
        jz      .map
        lea     rdx, [rax + 0x4000]
        cmp     rax, r13
        ja      .map
        cmp     rdx, r12
        ja      .refuse
.map:   mov     rax, r12
.page:  call    map_mmio_2m
        add     rax, 0x200000
        cmp     rax, r13
        jb      .page
        mov     rax, rdi
        pop     r13
        pop     r12
        pop     rbx
        ret
.refuse:
        xor     eax, eax
        pop     r13
        pop     r12
        pop     rbx
        ret

; lpc_rcba - EAX = the RCBA window's base (16 KB, GCS and NO_REBOOT in it)
; from an Intel LPC bridge at 00:1f.0 with RCBA enabled, or 0. Read at each
; call, so the refusal needs no state of the watchdog's. Preserves the rest.
lpc_rcba:
        push    rbx
        push    rcx
        mov     ebx, LPC_BDF
        xor     ecx, ecx
        call    pci_cfg_read32
        cmp     ax, PCI_VENDOR_INTEL
        jne     .none
        mov     ecx, 0xF0
        call    pci_cfg_read32
        test    eax, 1
        jz      .none
        and     eax, 0xFFFFC000
        jmp     .out
.none:  xor     eax, eax
.out:   pop     rcx
        pop     rbx
        ret

; dma_pages(count): zeroed, contiguous, below 4 GB, from the slot's pool
svc_dma_pages:
        test    edi, edi
        jz      .none
        cmp     edi, DMA_POOL_PAGES     ; before the sum, which would wrap
        ja      .none
        mov     eax, [dma_used]
        add     eax, edi
        cmp     eax, DMA_POOL_PAGES
        ja      .none
        push    rdi
        mov     eax, [dma_used]
        shl     eax, 12
        lea     rdx, [dma_pool]
        add     rdx, rax
        push    rdx
        mov     ecx, edi
        shl     ecx, 9
        mov     rdi, rdx
        xor     eax, eax
        rep     stosq
        pop     rax
        pop     rdi
        add     [dma_used], edi
        ret
.none:  xor     eax, eax
        ret

svc_ticks_ms:
        call    ticks_ms
        ret

; pit_wait(ms): 1..1000 ms on the PIT
svc_pit_wait:
        mov     ecx, edi
        cmp     ecx, 1
        jae     .lo
        mov     ecx, 1
.lo:    cmp     ecx, 1000
        jbe     .w
        mov     ecx, 1000
.w:     mov     ax, PIT_1MS
        call    pit_wait
        dec     ecx
        jnz     .w
        xor     eax, eax
        ret

; serial_line(ptr, len): "part: " and up to 120 bytes, raw
svc_serial_line:
        push    rbx
        lea     rdx, [l_buf]
        mov     dword [rdx], 'part'
        mov     word [rdx + 4], ': '
        add     rdx, 6
        mov     ecx, esi
        cmp     ecx, 120
        jbe     .c
        mov     ecx, 120
.c:     test    ecx, ecx
        jz      .end
        mov     al, [rdi]
        cmp     al, 0x20
        jb      .q
        cmp     al, 0x7E
        jbe     .put
.q:     mov     al, '?'
.put:   mov     [rdx], al
        inc     rdx
        inc     rdi
        dec     ecx
        jmp     .c
.end:   mov     byte [rdx], 13
        mov     byte [rdx + 1], 10
        mov     byte [rdx + 2], 0
        lea     rsi, [l_buf]
        call    serial_raw_puts
        pop     rbx
        xor     eax, eax
        ret

; -------------------------------------------------------- the upcalls ---
; Each preserves every register but RAX (more than the ABI asks).

; the queues: RDI = the queue, ESI = its head index address's offset... kept
; simple: one macro per push.
%macro EQ_PUSH 3                        ; queue, head, tail; R8B a, R9B dy, R10B b, AH kind, R11D tag, EDX k
        mov     eax, [%2]
        lea     ecx, [rax + 1]
        and     ecx, EQ_N - 1
        cmp     ecx, [%3]
        je      %%full
        shl     eax, 4
        lea     rdi, [%1]
        add     rdi, rax
        mov     [rdi + EQ_KEY], r8b
        mov     [rdi + EQ_DY], r9b
        mov     [rdi + EQ_B], r10b
        mov     [rdi + EQ_KIND], bl
        mov     [rdi + EQ_TAG], r11d
        mov     [rdi + EQ_K], edx
        mov     [%2], ecx
        jmp     %%done
%%full:
        inc     dword [cnt_d]           ; an event lost to a full queue is a disagreement
%%done:
%endmacro

up_key_shadow:
        SAVE_ALL
        mov     r8d, edi
        xor     r9d, r9d
        xor     r10d, r10d
        xor     ebx, ebx
        mov     r11d, [feed_tag]
        inc     dword [part_events]
        mov     edx, [part_events]
        EQ_PUSH pkq, pkq_head, pkq_tail
        RESTORE_ALL
        ret

up_mouse_shadow:
        SAVE_ALL
        mov     r8d, edi
        mov     r9d, esi
        mov     r10d, edx
        mov     ebx, 1
        mov     r11d, [feed_tag]
        inc     dword [part_events]
        mov     edx, [part_events]
        EQ_PUSH pmq, pmq_head, pmq_tail
        RESTORE_ALL
        ret

up_key_live:
        SAVE_ALL
        inc     dword [part_events]
        mov     eax, [lkq_head]
        lea     ecx, [rax + 1]
        and     ecx, LKQ_N - 1
        cmp     ecx, [lkq_tail]
        jne     .room
        call    note_overflow
        jmp     .out
.room:  shl     eax, 4
        lea     rdx, [lkq]
        add     rdx, rax
        mov     [rdx], dil
        mov     [rdx + 8], rsi
        mov     [lkq_head], ecx
.out:   RESTORE_ALL
        ret

up_mouse_live:
        SAVE_ALL
        inc     dword [part_events]
        inc     dword [cnt_pk]
        cmp     qword [obs_page + OBS_MOUSE_ID], 0
        jne     .id
        mov     qword [obs_page + OBS_MOUSE_ID], 1      ; a mouse spoke (the part owns the port)
.id:    call    mouse_sink
        RESTORE_ALL
        ret

; mouse_sink - RDI = dx, RSI = dy (positive upwards), RDX = buttons, RCX =
; the stamp: where mouse_byte's completed packet goes (PARTS.md: the clamp,
; the cell word, the buttons, the presses, OBS_PACKETS, the mouse ring).
; Main loop context only.
mouse_sink:
        mov     r9, rcx                 ; the stamp
        mov     r10d, edx               ; the buttons
        movsx   rax, dil
        mov     rcx, [obs_page + OBS_PTR_X]
        add     rcx, rax
        test    rcx, rcx
        jns     .x_low_ok
        xor     ecx, ecx
.x_low_ok:
        mov     eax, [scr_cols]
        shl     eax, 4
        dec     eax
        cmp     rcx, rax
        jbe     .x_ok
        mov     rcx, rax
.x_ok:
        mov     [obs_page + OBS_PTR_X], rcx
        movsx   rax, sil
        mov     rdx, [obs_page + OBS_PTR_Y]
        sub     rdx, rax
        test    rdx, rdx
        jns     .y_low_ok
        xor     edx, edx
.y_low_ok:
        mov     eax, [scr_rows]
        shl     eax, 4
        dec     eax
        cmp     rdx, rax
        jbe     .y_ok
        mov     rdx, rax
.y_ok:
        mov     [obs_page + OBS_PTR_Y], rdx
        shr     rdx, 4
        shl     rdx, 16
        shr     rcx, 4
        or      rdx, rcx
        mov     [obs_page + OBS_PTR_CELL], rdx
        mov     r8d, edx
        mov     eax, r10d
        and     eax, 7
        mov     ecx, [mse_prev]
        mov     [mse_prev], eax
        mov     [obs_page + OBS_BUTTONS], rax
        not     ecx
        and     ecx, eax
        inc     qword [obs_page + OBS_PACKETS]
        cmp     qword [obs_page + OBS_PTR_PENDING], 0
        jne     .pending
        mov     [obs_page + OBS_PTR_STAMP], r9
        mov     qword [obs_page + OBS_PTR_PENDING], 1
.pending:
        mov     ebx, [mse_head]
        mov     edx, ebx
        inc     edx
        and     edx, MSE_RING_SIZE - 1
        cmp     edx, [mse_tail]
        jne     .room
        call    note_overflow
        ret
.room:
        shl     ebx, 4
        lea     rsi, [mse_ring]
        add     rsi, rbx
        mov     [rsi + ME_STAMP], r9
        mov     [rsi + ME_CELL], r8d
        mov     [rsi + ME_BUTTONS], al
        mov     [rsi + ME_PRESSED], cl
        mov     word [rsi + ME_PRESSED + 1], 0
        mov     [mse_head], edx
        ret

; ------------------------------------------------ the raw ring's stubs ---
; With a part loaded these are IRQ1's and IRQ12's gates (molt_boot sets
; them); with none, ring 7d's stay.

irq1_part:
        SAVE_ALL
        call    part_service
        mov     al, 0x20
        out     0x20, al
        RESTORE_ALL
        iretq

irq12_part:
        SAVE_ALL
        call    part_service
        mov     al, 0x20
        out     0xA0, al
        out     0x20, al
        RESTORE_ALL
        iretq

; part_service - the status byte first, then the byte, while the buffer is
; full: each into the raw ring with its stamp and sequence number; in
; shadow, also where ring 7d puts it (kbd_push, mouse_byte), the generic's
; completed packet noted beside.
part_service:
.next:
        in      al, 0x64
        test    al, 1
        jz      .done
        movzx   r12d, al                ; the status
        in      al, 0x60
        movzx   r13d, al                ; the byte
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r14, rax                ; the stamp
        mov     [human_tsc], rax        ; ring 9b: a human byte's time (HANDS.md 1): one instruction
        mov     r15d, [raw_seq]         ; the sequence number
        mov     ebp, -1                 ; the entry, or none when full
        cmp     dword [cmp_ended], 0    ; shadow's comparison over: the part is given nothing more
        jne     .route
        mov     eax, [raw_head]
        mov     edx, eax
        sub     edx, [raw_tail]
        cmp     edx, RAW_N
        jb      .room
        call    note_overflow
        cmp     dword [part_state], ST_SHADOW
        jne     .route
        mov     dword [cmp_ended], 1    ; PARTS.md, "Overflows": the comparison ends here
        mov     [cmp_end], r15d
        jmp     .route
.room:
        and     eax, RAW_N - 1
        mov     ebp, eax
        shl     eax, 4
        lea     rdi, [raw_ring]
        add     rdi, rax
        mov     [rdi + RW_STATUS], r12b
        mov     [rdi + RW_DATA], r13b
        mov     byte [rdi + RW_FLAGS], 0
        mov     [rdi + RW_SEQ], r15d
        mov     [rdi + RW_STAMP], r14
.route:
        cmp     dword [part_state], ST_SHADOW
        jne     .publish
        test    r12b, 0x20
        jnz     .mouse
        mov     eax, [kbd_head]
        lea     rdi, [kbd_seq]
        mov     [rdi + rax*4], r15d
        lea     edx, [rax + 1]
        and     edx, KBD_RING_SIZE - 1
        cmp     edx, [kbd_tail]
        jne     .kpush
        call    note_overflow
.kpush:
        mov     eax, r13d
        call    kbd_push
        jmp     .publish
.mouse:
        mov     rax, [obs_page + OBS_PACKETS]
        push    rax
        mov     eax, [mse_head]
        push    rax
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        push    rax
        mov     eax, r13d
        call    mouse_byte
        pop     rcx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, rcx
        lea     rcx, [tsc_gen]
        call    tsc_tally
        pop     rcx                     ; the ring's head before
        pop     rdx                     ; the packets before
        cmp     rdx, [obs_page + OBS_PACKETS]
        je      .publish
        cmp     ecx, [mse_head]
        jne     .ring_ok
        call    note_overflow
.ring_ok:
        test    ebp, ebp
        js      .no_flag
        mov     eax, ebp
        shl     eax, 4
        lea     rdi, [raw_ring]
        or      byte [rdi + rax + RW_FLAGS], 1
.no_flag:
        cmp     dword [cmp_ended], 0    ; the comparison over: the generic's packet is not queued
        jne     .publish
        movzx   r8d, byte [mse_pkt + 1]
        movzx   r9d, byte [mse_pkt + 2]
        movzx   r10d, byte [mse_pkt]
        and     r10d, 7
        mov     ebx, 1
        mov     r11d, r15d
        mov     edx, 1
        lock xadd [gen_events], edx
        inc     edx
        EQ_PUSH gmq, gmq_head, gmq_tail
.publish:
        inc     dword [raw_seq]
        test    ebp, ebp
        js      .next
        inc     dword [raw_head]
        jmp     .next
.done:
        ret

; note_overflow - an entry dropped because its ring was full (PARTS.md,
; "Overflows"): counted in the obs page, and, between two main loop turns
; only, the pets stopped for the boot. Preserves every register.
note_overflow:
        inc     qword [obs_page + OBS_MOLT_OVF]
        cmp     dword [in_wait], 0
        jne     .ret
        mov     dword [overflow], 1
.ret:   ret

; ------------------------------------------------ the main loop, polled --

; part_loop - the main loop on a boot that loaded a part (PARTS.md: it
; polls instead of halting): the heartbeat and the pet, the raw ring fed
; to the part, shadow's comparison, the health mark, then ring 7d's turn -
; keys (the generic's, or the part's in live), packets, the trial, the app.
part_loop:
        call    five_check              ; ring 9b: a try's five minutes (HANDS.md 5.4)
        call    order_poll              ; ring 8b: the serial order line
        cmp     dword [mouse_announced], 0
        jne     .announced
        cmp     qword [obs_page + OBS_PACKETS], 0
        je      .announced
        mov     dword [mouse_announced], 1
        lea     rsi, [msg_mouse]
        call    serial_raw_puts
.announced:
        call    molt_turn
        call    feed_raw
        cmp     dword [part_state], ST_SHADOW
        jne     .compared
        xor     edi, edi
        call    shadow_compare
.compared:
        call    disk_main               ; ring 8d: the handover, a finding's notes, the sweep
        cmp     dword [health_done], 0
        jne     .turn
        cmp     dword [disk_state], ST_SHADOW   ; ring 8d: a shadow boot's mark waits for the sweep too
        jne     .mark_time
        cmp     dword [sw_ended], 1     ; 0: the sweep runs; 1: it ended on this turn; 2: before
        jb      .turn
        ja      .mark_time
        mov     dword [sw_ended], 2     ; item 17's third review, E: the turn that ran the last
        jmp     .turn                   ; chunk runs no fp_step and no mark; they start on the next
.mark_time:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [ready_tsc]
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, HEALTH_MS
        cmp     rax, rcx
        jb      .turn
        call    link_line               ; ring 8d: the ahci: line, once, only on a boot that was asked
        cmp     dword [disk_state], ST_SHADOW   ; ring 8d (the owner's word of 15 December 2026):
        jne     .mark                           ; a shadow boot's fingerprints, FP_STEP sectors a
        cmp     dword [fpc_done], 0             ; turn from the mark's time on; the mark waits
        jne     .mark                           ; for the pass's end
        mov     eax, FP_STEP
        call    fp_step
        test    eax, eax
        jz      .turn
.mark:
        call    health_mark
.turn:
        cli
        cmp     dword [part_state], ST_LIVE
        je      .live_keys
        mov     eax, [kbd_tail]
        cmp     eax, [kbd_head]
        jne     .have
        jmp     .mouse_q
.live_keys:
        mov     eax, [lkq_tail]
        cmp     eax, [lkq_head]
        jne     .have_live
.mouse_q:
        mov     eax, [mse_tail]
        cmp     eax, [mse_head]
        jne     .have_mouse
        cmp     dword [trial_active], 0
        jne     .trial_turn
        cmp     dword [app_running], 0
        jne     .app_turn
        sti
        pause
        jmp     part_loop
.have_mouse:
        sti
        call    mouse_next
        test    al, al
        jz      part_loop
        call    click_dispatch
        jmp     part_loop
.app_turn:
        sti
        call    app_step_maybe
        pause
        jmp     part_loop
.trial_turn:
        sti
        call    trial_step
        pause
        jmp     part_loop
.have:
        sti
        call    kbd_next_shadow
        test    al, al
        jz      part_loop
        movzx   ebx, al
        call    handle_key
        jmp     part_loop
.have_live:
        mov     ecx, eax
        inc     eax
        and     eax, LKQ_N - 1
        mov     [lkq_tail], eax
        sti
        shl     ecx, 4
        lea     rdx, [lkq]
        add     rdx, rcx
        mov     rax, [rdx + 8]
        mov     [key_stamp], rax
        movzx   ebx, byte [rdx]
        inc     qword [obs_page + OBS_KEYS]
        call    handle_key
        jmp     part_loop

; kbd_next_shadow - kbd_next, and the generic's key noted for the
; comparison: its frontier (the sequence after the last byte it popped)
; and, for a key, the event tagged with that byte's sequence number.
kbd_next_shadow:
        push    r12
        mov     r12d, [kbd_tail]
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        push    rax
        call    kbd_next
        pop     rcx
        push    rax                     ; AL, the key
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, rcx
        lea     rcx, [tsc_gen]
        call    tsc_tally
        pop     rax
        mov     ecx, [kbd_tail]
        cmp     ecx, r12d
        je      .out
        dec     ecx
        and     ecx, KBD_RING_SIZE - 1
        lea     rdx, [kbd_seq]
        mov     r11d, [rdx + rcx*4]
        lea     edx, [r11 + 1]
        mov     [gen_kfront], edx
        test    al, al
        jz      .out
        cmp     dword [cmp_ended], 0    ; the comparison over at cmp_end
        je      .queue
        cmp     r11d, [cmp_end]
        jae     .out
.queue:
        push    rax
        push    rbx
        push    rdi
        movzx   r8d, al
        xor     r9d, r9d
        xor     r10d, r10d
        xor     ebx, ebx
        mov     edx, 1
        lock xadd [gen_events], edx
        inc     edx
        EQ_PUSH gkq, gkq_head, gkq_tail
        pop     rdi
        pop     rbx
        pop     rax
.out:
        pop     r12
        ret

; feed_raw - every raw entry, in order, to the part's byte(status, data,
; stamp, svc) - the shadow table or the live one. The counts: a keyboard
; byte fed; in shadow a byte that completed the generic's packet.
; Clobbers registers freely but RBX, RBP, R12-R15.
feed_raw:
        push    rbx
        push    r12
        push    r13
        push    r14
        push    r15
        cmp     dword [part_state], 0   ; ring 8d: i8042's part not loaded (the disk slot alone)
        je      .done
.next:
        mov     eax, [raw_tail]
        cmp     eax, [raw_head]
        je      .done
        and     eax, RAW_N - 1
        shl     eax, 4
        lea     rsi, [raw_ring]
        add     rsi, rax
        movzx   r12d, byte [rsi + RW_STATUS]
        movzx   r13d, byte [rsi + RW_DATA]
        movzx   r14d, byte [rsi + RW_FLAGS]
        mov     r15d, [rsi + RW_SEQ]
        mov     rbx, [rsi + RW_STAMP]
        mov     [feed_tag], r15d
        test    r12b, 0x20
        jnz     .m
        inc     dword [cnt_kb]
        jmp     .call
.m:     cmp     dword [part_state], ST_SHADOW
        jne     .call
        test    r14b, 1
        jz      .call
        inc     dword [cnt_pk]
.call:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [tsc_t0], rax
        mov     edi, r12d
        mov     esi, r13d
        mov     rdx, rbx
        lea     rcx, [svc3_shadow]
        cmp     dword [part_state], ST_LIVE
        jne     .table
        lea     rcx, [svc3_live]
.table:
        mov     eax, PH_BYTE
        call    part_call
        cmp     dword [part_state], ST_SHADOW
        jne     .fed
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [tsc_t0]
        lea     rcx, [tsc_part]
        call    tsc_tally
.fed:
        lea     eax, [r15 + 1]
        mov     [fed_seq], eax
        inc     dword [raw_tail]
        jmp     .next
.done:
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbx
        ret

; ------------------------------------------------ shadow's comparison ----

; shadow_compare - EDI = 1 at a count point. The generic's k-th key against
; the part's, and its k-th packet against the part's, over the positions
; both have reached: a difference is one disagreement. At a count point the
; events one side has beyond the other are disagreements too - those whose
; bytes both sides have taken (tagged below both frontiers), so input still
; in flight is never counted.
shadow_compare:
        push    rbx
        push    r12
        push    r13
        push    r14
        push    r15
        mov     r15d, edi
.keys:
        mov     eax, [gkq_tail]
        cmp     eax, [gkq_head]
        je      .mouse
        mov     ecx, [pkq_tail]
        cmp     ecx, [pkq_head]
        je      .mouse
        shl     eax, 4
        lea     r12, [gkq]
        add     r12, rax
        shl     ecx, 4
        lea     r13, [pkq]
        add     r13, rcx
        call    eq_pop_both_k
        mov     al, [r12 + EQ_KEY]
        cmp     al, [r13 + EQ_KEY]
        je      .keys
        mov     r14d, [r13 + EQ_K]
        call    disagree
        jmp     .keys
.mouse:
        mov     eax, [gmq_tail]
        cmp     eax, [gmq_head]
        je      .pairs_done
        mov     ecx, [pmq_tail]
        cmp     ecx, [pmq_head]
        je      .pairs_done
        shl     eax, 4
        lea     r12, [gmq]
        add     r12, rax
        shl     ecx, 4
        lea     r13, [pmq]
        add     r13, rcx
        call    eq_pop_both_m
        mov     eax, [r12]
        and     eax, 0x00FFFFFF
        mov     ecx, [r13]
        and     ecx, 0x00FFFFFF
        cmp     eax, ecx
        je      .mouse
        mov     r14d, [r13 + EQ_K]
        call    disagree
        jmp     .mouse
.pairs_done:
        test    r15d, r15d
        jz      .out
        ; the extras: keys below both keyboard frontiers
        mov     ebx, [fed_seq]
        cmp     ebx, [gen_kfront]
        jbe     .kf
        mov     ebx, [gen_kfront]
.kf:
.gk_extra:
        mov     eax, [gkq_tail]
        cmp     eax, [gkq_head]
        je      .pk_extra
        shl     eax, 4
        lea     r12, [gkq]
        add     r12, rax
        cmp     [r12 + EQ_TAG], ebx
        jae     .pk_extra
        inc     dword [gkq_tail]
        and     dword [gkq_tail], EQ_N - 1
        xor     r13d, r13d
        mov     r14d, [part_events]
        inc     r14d
        call    disagree
        jmp     .gk_extra
.pk_extra:
        mov     eax, [pkq_tail]
        cmp     eax, [pkq_head]
        je      .mouse_extras
        shl     eax, 4
        lea     r13, [pkq]
        add     r13, rax
        cmp     [r13 + EQ_TAG], ebx
        jae     .mouse_extras
        inc     dword [pkq_tail]
        and     dword [pkq_tail], EQ_N - 1
        xor     r12d, r12d
        mov     r14d, [r13 + EQ_K]
        call    disagree
        jmp     .pk_extra
.mouse_extras:                          ; packets below the part's frontier and the raw ring's
        mov     ebx, [fed_seq]
        cmp     ebx, [raw_seq]
        jbe     .mf
        mov     ebx, [raw_seq]
.mf:
.gm_extra:
        mov     eax, [gmq_tail]
        cmp     eax, [gmq_head]
        je      .pm_extra
        shl     eax, 4
        lea     r12, [gmq]
        add     r12, rax
        cmp     [r12 + EQ_TAG], ebx
        jae     .pm_extra
        inc     dword [gmq_tail]
        and     dword [gmq_tail], EQ_N - 1
        xor     r13d, r13d
        mov     r14d, [part_events]
        inc     r14d
        call    disagree
        jmp     .gm_extra
.pm_extra:
        mov     eax, [pmq_tail]
        cmp     eax, [pmq_head]
        je      .out
        shl     eax, 4
        lea     r13, [pmq]
        add     r13, rax
        cmp     [r13 + EQ_TAG], ebx
        jae     .out
        inc     dword [pmq_tail]
        and     dword [pmq_tail], EQ_N - 1
        xor     r12d, r12d
        mov     r14d, [r13 + EQ_K]
        call    disagree
        jmp     .pm_extra
.out:
        pop     r15
        pop     r14
        pop     r13
        pop     r12
        pop     rbx
        ret

eq_pop_both_k:
        mov     eax, [gkq_tail]
        inc     eax
        and     eax, EQ_N - 1
        mov     [gkq_tail], eax
        mov     eax, [pkq_tail]
        inc     eax
        and     eax, EQ_N - 1
        mov     [pkq_tail], eax
        ret
eq_pop_both_m:
        mov     eax, [gmq_tail]
        inc     eax
        and     eax, EQ_N - 1
        mov     [gmq_tail], eax
        mov     eax, [pmq_tail]
        inc     eax
        and     eax, EQ_N - 1
        mov     [pmq_tail], eax
        ret

; disagree - R12 = the generic's event or 0, R13 = the part's or 0, R14D =
; the position: one disagreement; the first sixteen a boot a note, "molt
; i8042 disagree <n> <k> <generic> <part>". Preserves RBX, R12-R15.
disagree:
        inc     dword [cnt_d]
        cmp     dword [cnt_dnotes], DISAGREE_NOTES
        jae     .ret
        inc     dword [cnt_dnotes]
        push    rbx
        lea     rdi, [note_text]
        lea     rsi, [w_molt_sp]
        call    str_copy
        xor     eax, eax
        call    put_slot
        lea     rsi, [w_sp_disagree_sp]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, r14d
        call    put_dec
        mov     al, ' '
        stosb
        mov     rsi, r12
        call    put_event
        mov     al, ' '
        stosb
        mov     rsi, r13
        call    put_event
        mov     byte [rdi], 0
        lea     rsi, [note_text]
        call    molt_note
        pop     rbx
.ret:   ret

; put_event - RSI = a queue entry or 0: "k<hex>", "m<dx>,<dy>,<b>" or "-".
put_event:
        test    rsi, rsi
        jnz     .some
        mov     al, '-'
        stosb
        ret
.some:
        push    rsi
        cmp     byte [rsi + EQ_KIND], 0
        jne     .m
        mov     al, 'k'
        stosb
        movzx   eax, byte [rsi + EQ_KEY]
        mov     ecx, 2
        call    put_hex_n
        pop     rsi
        ret
.m:
        mov     al, 'm'
        stosb
        movsx   eax, byte [rsi + EQ_KEY]
        call    put_sdec
        mov     al, ','
        stosb
        mov     rsi, [rsp]
        movsx   eax, byte [rsi + EQ_DY]
        call    put_sdec
        mov     al, ','
        stosb
        mov     rsi, [rsp]
        movzx   eax, byte [rsi + EQ_B]
        call    put_dec
        pop     rsi
        ret

; put_sdec - EAX = a signed value: decimal with its sign. Clobbers RAX, RCX, RDX, R8.
put_sdec:
        test    eax, eax
        jns     .pos
        push    rax
        mov     al, '-'
        stosb
        pop     rax
        neg     eax
.pos:   mov     eax, eax
        call    put_dec
        ret

; ------------------------------------------------ count points ----------

; count_note - "molt i8042 count <n> <keys> <packets> <d>".
count_note:
        lea     rdi, [note_text]
        lea     rsi, [w_molt_sp]
        call    str_copy
        xor     eax, eax
        call    put_slot
        lea     rsi, [w_sp_count_sp]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [cnt_kb]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [cnt_pk]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [cnt_d]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [note_text]
        call    molt_note
        ret

; count_point - PARTS.md: the raw ring drained into the part, the
; comparison's extras counted, then the slot's count note.
count_point:
        call    feed_raw
        cmp     dword [part_state], ST_SHADOW
        jne     .note
        mov     edi, 1
        call    shadow_compare
.note:
        call    count_notes
        ret

; count_notes - ring 8d: the count note of each slot still loaded, in the
; table's order: i8042's when its part loaded; the disk's when its part
; loaded and no finding has demoted it this boot.
count_notes:
        cmp     dword [part_state], 0
        je      .disk
        call    count_note
.disk:
        cmp     dword [disk_state], 0
        je      .ret
        cmp     dword [disk_demoted], 0
        jne     .ret
        call    disk_count_note
.ret:   ret

; disk_count_note - "molt disk count <n> <sweeps> <reads> <d>" (PARTS.md,
; "The notes, for the disk slot").
disk_count_note:
        lea     rdi, [note_text]
        lea     rsi, [w_molt_sp]
        call    str_copy
        mov     eax, SLOT_DISK
        call    put_slot
        lea     rsi, [w_sp_count_sp]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        call    disk_counts_text
        mov     byte [rdi], 0
        lea     rsi, [note_text]
        call    molt_note
        ret

; disk_counts_text - " <sweeps> <reads> <d>" at RDI, this boot's.
disk_counts_text:
        mov     al, ' '
        stosb
        mov     eax, [dk_sweeps]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [dk_reads]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [dk_d]
        call    put_dec
        ret

; disk_main - ring 8d, at each main loop turn on a boot that loaded the disk
; slot: the handover at the first; a finding's notes; in shadow, one chunk
; of the sweep a turn, and when the sweep ends, whole or stopped, its line
; "S8: sweep disk <old ms> <part ms>" raw, after any finding's notes.
disk_main:
        cmp     dword [disk_state], 0
        je      .ret
        cmp     dword [gate_on], 0
        jne     .on
        call    disk_handover
.on:
        call    disk_journal
        cmp     dword [disk_state], ST_SHADOW
        jne     .ret
        cmp     dword [sw_ended], 0
        jne     .ret
        cmp     dword [disk_active], 0
        je      .end
        mov     eax, [sw_chunk]
        call    sweep_chunk
        inc     dword [sw_chunk]
        cmp     dword [disk_active], 0
        je      .end
        cmp     dword [sw_chunk], SWEEP_CHUNKS
        jb      .ret
        mov     dword [dk_sweeps], 1    ; all 1,024 chunks compared, no finding
.end:
        cmp     dword [fd_pending], 0   ; a finding's notes go first, at the next turn
        jne     .ret
        mov     dword [sw_ended], 1
        lea     rdi, [l_buf]
        lea     rsi, [msg_sweep]
        call    str_copy
        mov     rax, [sw_old_tsc]
        xor     edx, edx
        div     qword [tsc_per_ms]
        call    put_dec
        mov     al, ' '
        stosb
        mov     rax, [sw_part_tsc]
        xor     edx, edx
        div     qword [tsc_per_ms]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        call    s8_line
.ret:   ret

; health_mark - 60,000 ms after the ready line (PARTS.md, "The health
; mark"): "molt healthy <n>", the count note, then "S8: healthy <n>" raw.
; Ring 8d: on a boot that loaded the disk slot, the fingerprints are checked
; first, with their findings and repairs (an unrepairable one halts there):
; on a live boot here, in one turn; on a shadow boot over the turns before
; the mark (fp_step, from the main loop: the owner's word of 15 December
; 2026), so fpc_done is set and none is made here. Then the count notes of
; each slot still loaded.
health_mark:
        mov     dword [health_done], 1
        call    feed_raw
        cmp     dword [part_state], ST_SHADOW
        jne     .disk
        mov     edi, 1
        call    shadow_compare
.disk:
        cmp     dword [disk_state], 0
        je      .notes
        call    disk_journal
        cmp     dword [fpc_done], 0
        jne     .checked
        call    fp_check
.checked:
        call    disk_journal
.notes:
        lea     rdi, [note_text]
        lea     rsi, [w_molt_healthy]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [note_text]
        call    molt_note
        call    count_notes
        lea     rdi, [l_buf]
        lea     rsi, [w_s8_healthy]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        call    s8_line
        ret

; link_line - ring 8d (HANDOVER's note for item 21: sitting 1 records the
; chosen port's PxCMD, PxSCTL and PxSSTS; review B of the seed's two changes:
; CAP with them). Decided once a boot, from part_loop at the first turn past
; the health mark's 60 s, before the mark's own disk work (a shadow boot's
; fingerprint pass, the mark's notes). It prints only on a boot that was
; asked something: an order line was read (order_heard; each such line has
; had its own order: answer) or the disk slot was loaded. A boot sent no
; order, with no disk part, gets not one new byte, as PARTS.md's "The
; medians" and ring 8a's frozen check require. One raw line,
;   ahci: port 0x<pp> cap 0x<CAP> cmd 0x<PxCMD> sctl 0x<PxSCTL> ssts 0x<PxSSTS>
; (79 bytes with CR LF, 80 with the NUL, in l_buf's 160): the HBA's CAP and
; the three registers of the port disk_select chose, read one after the
; other before any is printed, raw and whole (CAP.SALP is bit 26; ALPE and
; ASP are PxCMD bits 26 and 27; IPM and SPD PxSCTL bits 11:8 and 7:4; DET
; and IPM PxSSTS bits 3:0 and 11:8). It only reads: nothing is written to
; the controller, nothing is journaled, nothing goes through the gate, and
; no part is called. Its own prefix, as ring 7c's i8042: lines: no S7: or
; S8: count moves. Clobbers RAX, RCX, RDX, RSI, RDI; preserves the rest.
link_line:
        cmp     dword [link_said], 0
        jne     .ret
        mov     dword [link_said], 1
        cmp     dword [order_heard], 0
        jne     .say
        cmp     dword [disk_state], 0
        je      .ret
.say:
        push    rbx
        push    r8
        push    r9
        push    r10
        push    r11
        mov     r11, [ahci_abar]
        mov     ebx, [r11 + HBA_CAP]
        mov     r11, [ahci_port_regs]
        mov     r8d, [r11 + PX_CMD]
        mov     r9d, [r11 + PXSCTL_REG]
        mov     r10d, [r11 + PX_SSTS]
        lea     rdi, [l_buf]
        lea     rsi, [msg_link_port]
        call    str_copy
        mov     eax, [ahci_port]
        mov     ecx, 2
        call    put_hex_n
        lea     rsi, [msg_link_cap]
        call    str_copy
        mov     eax, ebx
        mov     ecx, 8
        call    put_hex_n
        lea     rsi, [msg_link_cmd]
        call    str_copy
        mov     eax, r8d
        mov     ecx, 8
        call    put_hex_n
        lea     rsi, [msg_link_sctl]
        call    str_copy
        mov     eax, r9d
        mov     ecx, 8
        call    put_hex_n
        lea     rsi, [msg_link_ssts]
        call    str_copy
        mov     eax, r10d
        mov     ecx, 8
        call    put_hex_n
        mov     word [rdi], 0x0A0D
        mov     byte [rdi + 2], 0
        lea     rsi, [l_buf]
        call    serial_raw_puts
        pop     r11
        pop     r10
        pop     r9
        pop     r8
        pop     rbx
.ret:   ret

msg_link_port:          db 'ahci: port 0x', 0
msg_link_cap:           db ' cap 0x', 0
msg_link_cmd:           db ' cmd 0x', 0
msg_link_sctl:          db ' sctl 0x', 0
msg_link_ssts:          db ' ssts 0x', 0

; molt_discard_point - inside finish_line's cli, just after ring 7d's drop:
; in shadow, the discard's point is the next raw sequence number (PARTS.md,
; "The discard after a request"). Preserves every register.
molt_discard_point:
        cmp     dword [part_state], ST_SHADOW
        jne     .ret
        push    rax
        mov     eax, [raw_seq]
        mov     [disc_seq], eax
        pop     rax
.ret:   ret

; molt_finish - finish_line's discard. In shadow: the raw ring fed to the
; part, the key pairs both sides have reached compared as a turn does, then
; both sides' key events left below the point dropped with no disagreement
; and the generic's key frontier moved to it. Live: the raw ring fed first
; (the part's decoder keeps its state), then the keys it gave are dropped
; as ring 7d drops the generic's.
molt_finish:
        cmp     dword [part_state], ST_SHADOW
        je      .shadow
        cmp     dword [part_state], ST_LIVE
        jne     .ret
        call    feed_raw
        cli
        mov     eax, [lkq_head]
        mov     [lkq_tail], eax
        mov     eax, [mse_head]
        mov     [mse_tail], eax
        sti
.ret:   ret
.shadow:
        call    feed_raw
        xor     edi, edi
        call    shadow_compare
        mov     edx, [disc_seq]
        lea     rsi, [pkq]
.pk:    mov     eax, [pkq_tail]
        cmp     eax, [pkq_head]
        je      .gk
        mov     ecx, eax
        shl     ecx, 4
        cmp     [rsi + rcx + EQ_TAG], edx
        jae     .gk
        inc     eax
        and     eax, EQ_N - 1
        mov     [pkq_tail], eax
        jmp     .pk
.gk:    lea     rsi, [gkq]
.gk_next:
        mov     eax, [gkq_tail]
        cmp     eax, [gkq_head]
        je      .front
        mov     ecx, eax
        shl     ecx, 4
        cmp     [rsi + rcx + EQ_TAG], edx
        jae     .front
        inc     eax
        and     eax, EQ_N - 1
        mov     [gkq_tail], eax
        jmp     .gk_next
.front: cmp     [gen_kfront], edx
        jae     .ret
        mov     [gen_kfront], edx
        ret


; ---------------------------------------------------- the serial orders ---
; Ring 8b (stage8/PARTS.md, "The order line"). On a boot whose notebook held
; a molt note the main loop polls COM1's receiver. A line must begin
; "germos ". Six orders; a molt order is typed through handle_key, the path
; a click takes. Called from the top of both loops. Clobbers freely.

%define ORDER_MAX       40
; Ring 9b (stage9/HANDS.md): the hand lines' numbers.
%define HND_LINE_MAX    1054            ; 2.3: the longest exact hand line
%define HND_TURN_MAX    1056            ; 3.1: COM1's bytes read in a turn, and in a linger
%define HND_BUF         1056            ; the line's bytes kept; past it they are counted once more, not kept
%define HND_PFX_MAX     13              ; 2.2: the longest prefix, "germos facts "
%define HND_GAP_MS      20              ; 3.1 rule 2
%define HND_LINGER_MS   100             ; 3.1 rule 4
%define HND_HOLD_MS     500             ; 3.1 rules 2 and 4: a turn's waits, and the linger, at most (ruling 66)
%define HND_BUSY_MS     5000            ; 4: the owner's five seconds
%define HND_WORD_MS     3000            ; 6.6: the strip's word
%define HND_SEED_NAME   '5'             ; 5.3: the seed's name, fixed in its build
%define HND_TABLE_MAX   1024            ; the configuration table's entries believed at most
%define HK_KEYS         1               ; the prefix a hand line begins with
%define HK_LOOK         2
%define HK_FACTS        3
%define HK_SEED         4
%define HF_KEYS         1               ; the form an exact hand line matches
%define HF_LOOK         2
%define HF_FACTS        3
%define HF_BEGIN        4
%define HF_PUT          5
%define HF_END          6
%define HF_TRY          7
%define HF_KEEP         8
%define LOOK_CELLS      0x22000         ; look's copy: 512 columns by 260 rows, glass_init's largest
%define ANS_BUF         1664            ; an answer: a look row of 512 cells escaped, and its seal
%define ORDER_BUSY_MS   5000
%define ORDER_NOTICE_MS 3000
%define ORDER_RESET_MS  200

order_poll:
        cmp     dword [restart_pending], 0
        je      .hold
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, [restart_at]
        jae     order_do_reset
.hold:
        cmp     dword [hold_pending], 0 ; ring 8d: germos tco hold's 45 s
        je      .rx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, [hold_at]
        jb      .rx
        mov     dword [hold_pending], 0
        lea     rsi, [msg_order_hold_ok]
        jmp     serial_raw_puts
.rx:
        ; Ring 9b (HANDS.md 3.1): a look going out sends its next line and COM1 is
        ; not read (rule 5); a line that ended in the linger is answered before
        ; any byte is read (rule 4); else every byte waiting, to the line's end,
        ; as ring 8d's M1 reads them, but at most HND_TURN_MAX bytes this turn
        ; (rule 1), waiting up to HND_GAP_MS for each next byte after one has come
        ; this turn while the line is, or may still become, a hand line (rule 2).
        ; No line holds the machine (ruling 66): every such wait ends at once when
        ; a byte of the owner's waits (owner_waits, against this turn's start),
        ; and all of them HND_HOLD_MS after the turn's first byte (hl_end).
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [hl_since], rax         ; the turn's start
        cmp     dword [look_next], 0
        jne     look_step
        cmp     dword [hl_ready], 0
        je      .read
        mov     dword [hl_ready], 0
        jmp     hl_line_end
.read:
        mov     dword [hl_budget], HND_TURN_MAX
        xor     ebp, ebp                ; bytes read this turn
.next:
        cmp     dword [hl_budget], 0
        je      .ret
        call    com1_get
        jnc     .got
        test    ebp, ebp
        jz      .ret
        cmp     dword [hl_len], 0
        je      .ret
        cmp     dword [hl_dead], 0
        jne     .ret
        mov     ecx, HND_GAP_MS
        call    hl_wait
        jc      .ret                    ; no byte in 20 ms, the owner's byte, or 500 ms: unfinished
.got:
        test    ebp, ebp
        jnz     .counted
        call    hl_deadline             ; the turn's first byte: its waits end HND_HOLD_MS on
.counted:
        inc     ebp
        dec     dword [hl_budget]
        cmp     al, 13
        je      .eol
        cmp     al, 10
        je      .eol
        call    hl_take
        jmp     .next
.eol:
        cmp     dword [hl_len], 0
        je      .next                   ; an empty line is ignored (the LF of a CR LF)
        jmp     hl_line_end
.ret:   ret

; hl_line_end - the serial line in hl_buf has ended: a hand line goes to
; hand_line; any other is PARTS.md's, at most ORDER_MAX bytes, as ring 8b
; answers it. One line a turn. Clobbers freely.
hl_line_end:
        mov     ecx, [hl_len]
        mov     r12d, [hl_kind]
        mov     dword [hl_len], 0
        mov     dword [hl_kind], 0
        mov     dword [hl_dead], 0
        mov     dword [order_heard], 1  ; ring 8d: this boot was asked something (link_line)
        test    r12d, r12d
        jnz     hand_line
        cmp     ecx, ORDER_MAX
        ja      order_unknown
        lea     rsi, [hl_buf]
        lea     rdi, [ow_germos]
        mov     edx, 7
        call    order_prefix
        jne     order_unknown
        lea     rsi, [hl_buf + 7]
        sub     ecx, 7
        lea     rdi, [ow_count]
        call    order_word
        je      order_count
        lea     rdi, [ow_restart]
        call    order_word
        je      order_restart
        lea     rdi, [ow_molt]
        call    order_word
        je      order_molt
        lea     rdi, [ow_molt_slot]
        call    order_word
        je      order_molt
        lea     rdi, [ow_molt_take]
        call    order_word
        je      order_molt
        lea     rdi, [ow_molt_undo]
        call    order_word
        je      order_molt
        lea     rdi, [ow_molt_disk]     ; ring 8d: the disk slot's four orders
        call    order_word
        je      order_molt
        lea     rdi, [ow_molt_take_disk]
        call    order_word
        je      order_molt
        lea     rdi, [ow_disk_reset]
        call    order_word
        je      order_disk_reset
        lea     rdi, [ow_tco_hold]
        call    order_word
        je      order_tco_hold
order_unknown:
        lea     rsi, [msg_order_q]
        jmp     serial_raw_puts

; order_prefix - RSI, ECX = the line, RDI = the word, EDX = its length: ZF
; set when the line begins with the word. Preserves RSI, RCX.
order_prefix:
        cmp     ecx, edx
        jb      .no
        push    rsi
        push    rcx
        mov     ecx, edx
        repe    cmpsb
        pop     rcx
        pop     rsi
        ret
.no:    or      eax, 1                  ; ZF clear
        ret

; order_word - RSI, ECX = the order, RDI = a NUL-terminated word: ZF set when
; they are the same. Preserves RSI, RCX.
order_word:
        push    rdi
        xor     edx, edx
.l:     cmp     byte [rdi + rdx], 0
        je      .have
        inc     edx
        jmp     .l
.have:  pop     rdi
        cmp     ecx, edx
        jne     .out
        push    rsi
        push    rcx
        repe    cmpsb
        pop     rcx
        pop     rsi
.out:   ret

; order_count - read-only, never busy: this boot's counts.
order_count:
        lea     rdi, [order_out]
        lea     rsi, [msg_order_count]
        call    str_copy
        cmp     dword [disk_state], 0   ; ring 8d: a boot that loaded the disk slot answers its counts
        je      .i8042
        mov     eax, [dk_sweeps]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [dk_reads]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [dk_d]
        call    put_dec
        jmp     .end
.i8042:
        mov     eax, [cnt_kb]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [cnt_pk]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [cnt_d]
        call    put_dec
.end:
        mov     word [rdi], 0x0A0D
        mov     byte [rdi + 2], 0
        lea     rsi, [order_out]
        call    serial_raw_puts
        jmp     tsc_line

; order_restart - the line on serial, the notice on the console, and the
; reset order_poll makes when ORDER_NOTICE_MS have passed.
order_restart:
        cmp     dword [restart_pending], 0
        jne     .ret
        cmp     dword [trial_active], 0
        jne     order_busy
        cmp     dword [part_loaded], 0
        je      restart_road
        cmp     dword [health_done], 0
        jne     restart_road
        lea     rsi, [msg_order_unhealthy]
        jmp     serial_raw_puts
.ret:   ret

; restart_road - germos restart's road from its step 1 (PARTS.md), past the
; refusals above: the line on serial, the notice on the console, and the
; reset order_poll makes when ORDER_NOTICE_MS have passed. Ring 9b: also the
; road of seed try and of the five minutes (HANDS.md 5.4), taken from here.
restart_road:
        lea     rsi, [msg_order_restart]
        call    serial_raw_puts
        cmp     dword [cur_col], 0
        je      .say
        mov     al, 10
        call    console_putc
.say:
        lea     rsi, [msg_restarting]
        call    console_puts
        mov     al, 10
        call    console_putc
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, ORDER_NOTICE_MS
        add     rax, rcx
        mov     [restart_at], rax
        mov     dword [restart_pending], 1
        ret

; tsc_tally - RAX = cycles, RCX = a histogram of TSC_BUCKETS dwords: one
; more in the bucket of cycles / TSC_SHIFT's width, the last bucket catching
; the rest. Preserves every other register.
%define TSC_BUCKETS     1024
%define TSC_SHIFT       2
tsc_tally:
        shr     rax, TSC_SHIFT
        cmp     rax, TSC_BUCKETS - 1
        jbe     .in
        mov     eax, TSC_BUCKETS - 1
.in:    lock inc dword [rcx + rax * 4]
        ret

; tsc_median - RSI = a histogram: EAX = its median in cycles, EDX = its count.
tsc_median:
        xor     edx, edx
        xor     ecx, ecx
.sum:   add     edx, [rsi + rcx * 4]
        inc     ecx
        cmp     ecx, TSC_BUCKETS
        jb      .sum
        mov     r8d, edx
        shr     r8d, 1
        xor     ecx, ecx
        xor     eax, eax
.walk:  add     eax, [rsi + rcx * 4]
        cmp     eax, r8d
        ja      .got
        inc     ecx
        cmp     ecx, TSC_BUCKETS - 1
        jb      .walk
.got:   mov     eax, ecx
        shl     eax, TSC_SHIFT
        ret

; tsc_line - a shadow boot's count point: "tsc: i8042 <boot> generic <median>
; part <median> bytes <n>", raw and never on the notebook.
tsc_line:
        cmp     dword [part_state], ST_SHADOW
        jne     .ret
        lea     rdi, [order_out]
        lea     rsi, [msg_tsc_a]
        call    str_copy
        mov     eax, [boot_n]
        call    put_dec
        lea     rsi, [msg_tsc_b]
        call    str_copy
        push    rdi
        lea     rsi, [tsc_gen]
        call    tsc_median
        pop     rdi
        call    put_dec
        lea     rsi, [msg_tsc_c]
        call    str_copy
        push    rdi
        lea     rsi, [tsc_part]
        call    tsc_median
        pop     rdi
        push    rdx
        call    put_dec
        lea     rsi, [msg_tsc_d]
        call    str_copy
        pop     rax
        call    put_dec
        mov     word [rdi], 0x0A0D
        mov     byte [rdi + 2], 0
        lea     rsi, [order_out]
        jmp     serial_raw_puts
.ret:   ret

msg_tsc_a:              db 'tsc: i8042 ', 0
msg_tsc_b:              db ' generic ', 0
msg_tsc_c:              db ' part ', 0
msg_tsc_d:              db ' bytes ', 0

order_busy:
        lea     rsi, [msg_order_busy]
        jmp     serial_raw_puts

; order_spin - ORDER_RESET_MS by the TSC, interrupts as they are.
order_spin:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r8, rax
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, ORDER_RESET_MS
.w:     rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, r8
        cmp     rax, rcx
        jb      .w
        ret

; order_do_reset - the count note, the disk's cache flushed, the TCO halted
; so that the firmware's boot leans on nothing, then the reset register, and
; two fallbacks. Returns only with "order: reset failed" said.
; Ring 8d (the owner's word of 25 December 2026): on a boot that loaded the
; disk slot the part's turns end before the fingerprint check. A pending
; finding is journaled; then disk_active is cleared, and only it: disk_state
; and disk_demoted stay, so the disk's count note is still written and the
; slot is at the next boot as it was. From there every read and write is the
; old driver's (fp_read's "je old_rw", disk_gate's ".old"), and the flush
; always was: the check's reads, the count notes, any of i8042's pending
; disagree notes and the journal's notes. So no stray write of the part's
; can come after the check, which reads every fingerprinted sector after the
; part's last turn, and repairs, or halts on, any change in them. The
; check's findings are journaled at once, and demote as anywhere else. The
; last disk_journal is kept: a finding made by the count notes' own writes
; would be journaled there before the flush, but with the old driver serving
; them none comes. No main loop turn comes after a restart; after "order:
; reset failed" the boot runs on with the old driver alone.
order_do_reset:
        mov     dword [restart_pending], 0
        cmp     dword [disk_state], 0   ; ring 8d: the fingerprints first, with their findings
        je      .counts
        call    disk_journal
        mov     dword [disk_active], 0  ; ring 8d: no more part turns this boot; the old driver from here
        call    fp_check
        call    disk_journal
.counts:
        cmp     dword [part_loaded], 0
        je      .flush
        call    count_point
        call    tsc_line
        call    disk_journal            ; ring 8d: kept; nothing is pending here now (see above)
.flush:
        mov     eax, GATE_FLUSH         ; ring 8d: through the gate, on the old driver's turn
        xor     ebx, ebx
        lea     rdi, [flush_buf]
        call    disk_gate
        call    tco_halt
        mov     dx, 0xCF9
        mov     al, 0x06
        out     dx, al
        call    order_spin
        mov     dx, 0xCF9
        mov     al, 0x0E
        out     dx, al
        call    order_spin
        mov     al, 0xFE
        out     0x64, al
        call    order_spin
        lea     rsi, [msg_order_reset_failed]
        jmp     serial_raw_puts

; order_molt - RSI, ECX = the order ("molt ..."): any half-typed line older
; than the five-second rule emptied (line_empty, ring 9b), then "! " and the
; order typed, and Enter. "order: done" when the word has finished.
order_molt:
        cmp     dword [trial_active], 0
        jne     order_busy
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [order_last_key]
        mov     rdx, [tsc_per_ms]
        imul    rdx, rdx, ORDER_BUSY_MS
        cmp     rax, rdx
        jb      order_busy
        lea     rdi, [order_body]
        mov     [order_body_len], ecx
        rep     movsb
        call    app_close_if_running
        mov     dword [order_typing], 1
        ; Ring 9b (HANDS.md 6.7, ruling 19): any line, the owner's too, emptied
        ; over all its rows in one go. The Backspaces through handle_key that
        ; were here stopped at cur_col <= prompt_min, so a line past its first
        ; row never emptied and the loop hung.
        call    line_empty
        mov     ebx, '!'
        call    handle_key
        mov     ebx, ' '
        call    handle_key
        mov     dword [order_i], 0
.type:
        mov     eax, [order_i]
        cmp     eax, [order_body_len]
        jae     .enter
        lea     rdx, [order_body]
        movzx   ebx, byte [rdx + rax]
        inc     dword [order_i]
        call    handle_key
        jmp     .type
.enter:
        mov     ebx, 13
        call    handle_key
        mov     dword [order_typing], 0
        lea     rsi, [msg_order_done]
        jmp     serial_raw_puts

; order_disk_reset - ring 8d, "germos disk reset" (PARTS.md, "The orders"):
; the four key sectors read, a flush through the gate, the port's COMRESET
; and its reopening the old driver's way (timed), and the key sectors read
; again and compared. "order: disk reset ok <ms>" or "order: disk reset
; failed". Busy during a trial's sitting.
order_disk_reset:
        cmp     dword [trial_active], 0
        jne     order_busy
        call    reset_keys_lbas
        xor     r12d, r12d
.before:
        lea     rdx, [key_lbas]
        mov     ebx, [rdx + r12*4]
        mov     rdi, r12
        shl     rdi, 9
        lea     rcx, [key_tmp]
        add     rdi, rcx
        mov     eax, VBLK_T_IN
        call    old_rw
        inc     r12d
        cmp     r12d, 4
        jb      .before
        mov     eax, GATE_FLUSH
        xor     ebx, ebx
        lea     rdi, [flush_buf]
        call    disk_gate
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r13, rax
        call    disk_port_reset
        jc      .failed
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, r13
        xor     edx, edx
        div     qword [tsc_per_ms]
        mov     r13, rax                ; the reset's milliseconds
        xor     r12d, r12d
.after:
        lea     rdx, [key_lbas]
        mov     ebx, [rdx + r12*4]
        mov     eax, VBLK_T_IN
        lea     rdi, [gate_a]
        call    old_rw
        mov     rsi, r12
        shl     rsi, 9
        lea     rcx, [key_tmp]
        add     rsi, rcx
        lea     rdi, [gate_a]
        mov     ecx, 64
        repe    cmpsq
        jne     .failed
        inc     r12d
        cmp     r12d, 4
        jb      .after
        lea     rdi, [order_out]
        lea     rsi, [msg_order_reset_ok]
        call    str_copy
        mov     rax, r13
        call    put_dec
        mov     word [rdi], 0x0A0D
        mov     byte [rdi + 2], 0
        lea     rsi, [order_out]
        jmp     serial_raw_puts
.failed:
        lea     rsi, [msg_order_reset_bad]
        jmp     serial_raw_puts

; reset_keys_lbas - the four key sectors' LBAs, as the handover sets them
; (a boot that did not load the disk slot has no handover).
reset_keys_lbas:
        xor     eax, eax
        mov     [key_lbas], eax
        mov     dword [key_lbas + 4], 1
        mov     eax, [part_notes + PART_BASE]
        mov     [key_lbas + 8], eax
        mov     eax, [part_home + PART_BASE]
        mov     [key_lbas + 12], eax
        ret

; order_tco_hold - ring 8d, "germos tco hold": the watchdog halted and read
; back, then 45 s with the main loop running and no pet; order_poll answers
; "order: tco hold ok" when they have passed. With no armed watchdog, or a
; halt that did not hold, "order: tco hold failed" at once, and the pets go
; on. After an ok the boot stays unguarded until a restart.
order_tco_hold:
        cmp     dword [hold_pending], 0
        jne     order_busy
        cmp     dword [tco_armed], 0
        je      .failed
        call    tco_halt
        mov     edx, [tco_base]
        add     edx, TCO1_CNT
        in      ax, dx
        test    ax, 0x0800
        jz      .failed
        mov     dword [tco_armed], 0
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, TCO_HOLD_MS
        add     rax, rcx
        mov     [hold_at], rax
        mov     dword [hold_pending], 1
        ret
.failed:
        lea     rsi, [msg_order_hold_bad]
        jmp     serial_raw_puts

ow_germos:              db 'germos ', 0
ow_count:               db 'count', 0
ow_molt_disk:           db 'molt disk', 0
ow_molt_take_disk:      db 'molt take disk', 0
ow_disk_reset:          db 'disk reset', 0
ow_tco_hold:            db 'tco hold', 0
msg_order_reset_ok:     db 'order: disk reset ok ', 0
msg_order_reset_bad:    db 'order: disk reset failed', 13, 10, 0
msg_order_hold_ok:      db 'order: tco hold ok', 13, 10, 0
msg_order_hold_bad:     db 'order: tco hold failed', 13, 10, 0
msg_sweep:              db 'S8: sweep disk ', 0
w_sp_sweeps_sp:         db ' sweeps ', 0
w_sp_reads_sp:          db ' reads ', 0
ow_restart:             db 'restart', 0
ow_molt:                db 'molt', 0
ow_molt_slot:           db 'molt i8042', 0
ow_molt_take:           db 'molt take i8042', 0
ow_molt_undo:           db 'molt undo', 0
msg_order_q:            db 'order: ?', 13, 10, 0
msg_order_busy:         db 'order: busy', 13, 10, 0
msg_order_done:         db 'order: done', 13, 10, 0
msg_order_restart:      db 'order: restart', 13, 10, 0
msg_order_unhealthy:    db 'order: not healthy yet', 13, 10, 0
msg_order_reset_failed: db 'order: reset failed', 13, 10, 0
msg_order_count:        db 'order: count ', 0
msg_restarting:         db 'restarting in 3 s', 0

; ------------------------------------------------------ ring 9b: the hands ---
; stage9/HANDS.md, plan item 3: the reader (above, in order_poll), the hand
; line judged exact, section 4's refusals, facts without the record, look, the
; linger, the handoff, hands off and on. Item 4 (below echo_putc): keys, the
; repeat, the line's owner, the hands' notes, the refusals at the words and
; the emptying. Item 7 (below line_empty): the record, the seed orders, the
; one routine that writes, the keep's flush and the five minutes.

; com1_get - CF clear and AL = a byte when COM1's receiver holds one; CF set
; when it is empty. Clobbers RAX, RDX.
com1_get:
        mov     dx, COM1_LSR
        in      al, dx
        test    al, 1
        jz      .none
        mov     dx, COM1
        in      al, dx
        clc
        ret
.none:  stc
        ret

; hl_wait - ECX = milliseconds: CF clear and AL = the first byte COM1
; receives within them; CF set when none came, when hl_end has passed (the
; turn's or the linger's HND_HOLD_MS, HANDS.md 3.1 rules 2 and 4), or at once
; when a byte of the owner's waits to be served (owner_waits): no line holds
; the machine (ruling 66). Clobbers RAX, RDX.
hl_wait:
        push    rcx
        push    r8
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r8, [tsc_per_ms]
        imul    r8, rcx
        add     r8, rax                 ; this wait's end
        cmp     r8, [hl_end]
        jbe     .poll
        mov     r8, [hl_end]            ; never past the turn's or the linger's end
.poll:  call    com1_get
        jnc     .out                    ; CF clear: a byte
        call    owner_waits
        jnz     .none                   ; the owner's byte is served first
        pause
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, r8
        jb      .poll
.none:  stc
.out:   pop     r8
        pop     rcx
        ret

; owner_waits - ZF clear when a byte of the owner's waits to be served
; (HANDS.md 3.1 rule 2): a human byte came since this turn began (hl_since;
; a mouse byte not yet a packet is in no ring), or a ring the loop serves
; holds an entry: the mouse ring; the raw ring with a part loaded; the live
; key queue on a live boot, else the keyboard ring. ZF set when none does.
; Interrupts stay on: each head and tail is one aligned dword. Preserves every
; register; the flags are not preserved.
owner_waits:
        push    rax
        mov     rax, [human_tsc]
        cmp     rax, [hl_since]
        ja      .yes
        mov     eax, [mse_tail]
        cmp     eax, [mse_head]
        jne     .yes
        cmp     dword [part_state], 0
        je      .kbd
        mov     eax, [raw_tail]
        cmp     eax, [raw_head]
        jne     .yes
        cmp     dword [part_state], ST_LIVE
        jne     .kbd
        mov     eax, [lkq_tail]         ; live: the generic's keyboard ring is not fed
        cmp     eax, [lkq_head]
        jne     .yes
        jmp     .no
.kbd:   mov     eax, [kbd_tail]
        cmp     eax, [kbd_head]
        jne     .yes
.no:    xor     eax, eax                ; ZF set
        pop     rax
        ret
.yes:   or      eax, 1                  ; ZF clear
        pop     rax
        ret

; hl_deadline - hl_end = now + HND_HOLD_MS: the end of a turn's waits for a
; line, or of the linger (ruling 66). Preserves every register; the flags are
; not preserved.
hl_deadline:
        push    rax
        push    rcx
        push    rdx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, HND_HOLD_MS
        add     rax, rcx
        mov     [hl_end], rax
        pop     rdx
        pop     rcx
        pop     rax
        ret

; hl_take - AL = a byte of the serial line, not its end: kept in hl_buf while
; the line is shorter than HND_BUF (every index stays below it), counted up to
; HND_BUF + 1, which is past every limit; while the line is at most HND_PFX_MAX
; long, whether it begins with, or may still become, one of section 2.2's
; prefixes. Preserves everything.
hl_take:
        push    rcx
        push    rdx
        mov     ecx, [hl_len]
        cmp     ecx, HND_BUF
        ja      .out                    ; counted out: one byte past the buffer says it all
        jae     .count
        lea     rdx, [hl_buf]
        mov     [rdx + rcx], al
.count:
        inc     ecx
        mov     [hl_len], ecx
        cmp     ecx, HND_PFX_MAX
        ja      .out
        cmp     dword [hl_dead], 0
        jne     .out
        call    hl_classify
.out:   pop     rdx
        pop     rcx
        ret

; hl_classify - the line so far (hl_len bytes, at most HND_PFX_MAX) against
; section 2.2's prefixes: hl_kind the prefix it begins with, hl_dead set when
; it agrees with none of them in their first bytes. Preserves everything.
hl_classify:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        xor     ebx, ebx                ; agrees with one
        lea     rdi, [hpx_keys]
        mov     eax, HK_KEYS
        call    .one
        lea     rdi, [hpx_look]
        mov     eax, HK_LOOK
        call    .one
        lea     rdi, [hpx_facts]
        mov     eax, HK_FACTS
        call    .one
        lea     rdi, [hpx_seed]
        mov     eax, HK_SEED
        call    .one
        test    ebx, ebx
        jnz     .alive
        mov     dword [hl_dead], 1
.alive: pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret
.one:                                   ; RDI = a NUL-terminated prefix, EAX = its kind
        push    rax
        xor     ecx, ecx
.len:   cmp     byte [rdi + rcx], 0
        je      .have
        inc     ecx
        jmp     .len
.have:  mov     edx, ecx                ; the prefix's length
        cmp     ecx, [hl_len]
        jbe     .cmp
        mov     ecx, [hl_len]
.cmp:   lea     rsi, [hl_buf]
        repe    cmpsb
        pop     rax
        jne     .ret
        mov     ebx, 1
        cmp     edx, [hl_len]
        ja      .ret
        mov     [hl_kind], eax
.ret:   ret

; hand_line - ECX = the length of a hand line in hl_buf (HANDS.md 2.2): the
; first of section 4's steps that applies gives its answer; then the linger.
; The order begins here: hand_t0 is its time, against which a keys order
; looks for the owner's byte (5.1). Clobbers freely.
hand_line:
        mov     [hand_len], ecx
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [hand_t0], rax
        mov     ecx, [hand_len]
        call    hand_exact              ; EAX = the form, 0 when the line is not exact
        test    eax, eax
        jz      .q
        mov     r13d, eax
        cmp     r13d, HF_FACTS
        je      hand_facts              ; never busy, answered with hands off
        cmp     r13d, HF_KEYS           ; step 2: the repeat, before hands off
        jne     .not_repeat
        cmp     dword [hk_last_valid], 0
        je      .not_repeat
        lea     rdi, [hl_buf + 12]      ; NN
        mov     ebx, 2
        call    hex_value
        cmp     eax, [hk_last_nn]
        je      hand_repeat
.not_repeat:
        cmp     dword [hands_off], 0
        jne     .off
        cmp     r13d, HF_KEEP
        je      .seed                   ; not busy, for a sitting or the owner
        cmp     dword [trial_active], 0
        jne     .busy
        cmp     r13d, HF_LOOK
        je      hand_look               ; busy for a sitting only
        call    human_recent
        test    eax, eax
        jnz     .busy
        cmp     r13d, HF_KEYS
        je      hand_keys               ; step 6: its own refusal, then its keys
.seed:  push    r13
        call    seed_record             ; step 5: the record, read afresh (7.6)
        pop     r13
        jc      .none
        cmp     r13d, HF_BEGIN          ; step 6: the order's own refusals, then the order
        je      seed_begin
        cmp     r13d, HF_PUT
        je      seed_put
        cmp     r13d, HF_END
        je      seed_end
        cmp     r13d, HF_TRY
        je      seed_try
        jmp     seed_keep
.none:  lea     rsi, [msg_h_seed_none]
        jmp     hand_say
.off:   lea     rsi, [msg_h_off]
        jmp     hand_say
.busy:  lea     rsi, [msg_h_busy]
        jmp     hand_say
.q:     lea     rsi, [msg_h_q]
        ; fall through

; hand_say - RSI = a NUL-terminated answer text: sealed and sent, then the
; linger. Clobbers freely.
hand_say:
        lea     rdi, [ans_buf]
        call    str_copy
        call    seal_send
        jmp     hand_linger

; seal_send - RDI = the end of a text begun at ans_buf: " ", its check sum,
; CR LF, sent raw on COM1 (HANDS.md 2.4). Clobbers RAX, RCX, RDX, RSI, RDI.
seal_send:
        lea     rsi, [ans_buf]
        mov     rcx, rdi
        sub     rcx, rsi
        mov     eax, 0xFFFFFFFF
        call    crc32_update
        not     eax
        mov     byte [rdi], ' '
        inc     rdi
        mov     ecx, 8
        call    put_hex
        mov     word [rdi], 0x0A0D
        mov     byte [rdi + 2], 0
        lea     rsi, [ans_buf]
        call    serial_raw_puts
        ret

; hand_linger - after the last line of an answer to a hand line (3.1 rule 4):
; up to HND_LINGER_MS for a first byte; a byte that comes begins the next
; line, read with up to HND_GAP_MS between bytes, whatever its prefix, at most
; HND_TURN_MAX bytes; a line that ends here is answered at the next turn's top
; (hl_ready); an empty line is ignored and the wait goes on. Every wait ends
; at once when a byte of the owner's waits, and the whole linger HND_HOLD_MS
; after its start (ruling 66): it never lasts longer. Clobbers freely.
hand_linger:
        call    hl_deadline             ; the linger's own 500 ms, from its start
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     r14, [tsc_per_ms]
        imul    r14, r14, HND_LINGER_MS
        add     r14, rax                ; the first byte's wait ends
        mov     r15d, HND_TURN_MAX      ; its own bytes, counted apart (ruling 38)
.wait:
        test    r15d, r15d
        jz      .ret
        call    com1_get
        jnc     .byte
        call    owner_waits
        jnz     .ret                    ; the owner's byte is served first
        pause
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, r14
        jb      .wait
.ret:   ret
.byte:
        dec     r15d
        cmp     al, 13
        je      .end
        cmp     al, 10
        je      .end
        call    hl_take
.more:
        test    r15d, r15d
        jz      .ret                    ; the linger's bytes spent: the line goes on at a later turn
        mov     ecx, HND_GAP_MS
        call    hl_wait
        jc      .ret                    ; no byte in 20 ms, the owner's byte, or 500 ms: unfinished
        dec     r15d
        cmp     al, 13
        je      .end
        cmp     al, 10
        je      .end
        call    hl_take
        jmp     .more
.end:
        cmp     dword [hl_len], 0
        je      .wait                   ; an empty line: the wait goes on to its end
        mov     dword [hl_ready], 1
        ret

; human_recent - EAX = 1 when a human byte came less than HND_BUSY_MS ago
; (HANDS.md 4), else 0. Clobbers RCX, RDX.
human_recent:
        mov     rcx, [human_tsc]
        test    rcx, rcx
        jz      .no
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, rcx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, HND_BUSY_MS
        cmp     rax, rcx
        jae     .no
        mov     eax, 1
        ret
.no:    xor     eax, eax
        ret

; hand_exact - ECX = the length of the line in hl_buf: EAX = its form (HF_*)
; when it is exact (HANDS.md 2.3), else 0. The length is checked against
; HND_LINE_MAX first, so every byte read lies below it and inside hl_buf.
; Clobbers RAX, RBX, RCX, RDX, RSI, RDI, R8.
hand_exact:
        cmp     ecx, HND_LINE_MAX
        ja      .no
        cmp     ecx, 10                 ; a text byte, a space and eight digits at least
        jb      .no
        lea     rsi, [hl_buf]
        lea     edx, [rcx - 9]          ; the text's length
        cmp     byte [rsi + rdx], ' '
        jne     .no
        lea     rdi, [rsi + rdx + 1]
        mov     ebx, 8
        call    hex_value               ; EAX, or CF
        jc      .no
        mov     r8d, eax                ; the check sum stated
        mov     ecx, edx
        mov     eax, 0xFFFFFFFF
        call    crc32_update
        not     eax
        cmp     eax, r8d
        jne     .no
        ; The forms of section 5 (RSI = the text, EDX = its length).
        cmp     edx, 11
        jne     .not_look
        lea     rdi, [hpx_look]
        mov     ecx, 11
        call    hand_lit
        jne     .no
        mov     eax, HF_LOOK
        ret
.not_look:
        cmp     edx, 12
        jne     .not_facts
        lea     rdi, [hpx_facts]
        mov     ecx, 12
        call    hand_lit
        jne     .no
        mov     eax, HF_FACTS
        ret
.not_facts:
        cmp     edx, 15
        jne     .not_end
        lea     rdi, [hf_end]
        mov     ecx, 15
        call    hand_lit
        mov     eax, HF_END
        je      .ret
        lea     rdi, [hf_try]
        mov     ecx, 15
        call    hand_lit
        jne     .no
        mov     eax, HF_TRY
        ret
.not_end:
        cmp     edx, 25                 ; germos seed keep SSSSSSSS
        jne     .not_keep
        lea     rdi, [hf_keep]
        mov     ecx, 17
        call    hand_lit
        jne     .no
        lea     rdi, [rsi + 17]
        mov     ecx, 8
        call    hex_run
        jc      .no
        mov     eax, HF_KEEP
        ret
.not_keep:
        cmp     edx, 91                 ; germos seed begin LLLLLLLL SHA
        jne     .not_begin
        lea     rdi, [hf_begin]
        mov     ecx, 18
        call    hand_lit
        jne     .no
        lea     rdi, [rsi + 18]
        mov     ecx, 8
        call    hex_run
        jc      .no
        cmp     byte [rsi + 26], ' '
        jne     .no
        lea     rdi, [rsi + 27]
        mov     ecx, 64
        call    hex_run
        jc      .no
        mov     eax, HF_BEGIN
        ret
.not_begin:
        cmp     edx, 1045               ; germos seed put IIII DATA
        jne     .not_put
        lea     rdi, [hf_put]
        mov     ecx, 16
        call    hand_lit
        jne     .no
        lea     rdi, [rsi + 16]
        mov     ecx, 4
        call    hex_run
        jc      .no
        cmp     byte [rsi + 20], ' '
        jne     .no
        lea     rdi, [rsi + 21]
        mov     ecx, 1024
        call    hex_run
        jc      .no
        mov     eax, HF_PUT
        ret
.not_put:                               ; germos keys NN K..., 1 to 24 keys
        cmp     edx, 17
        jb      .no
        cmp     edx, 15 + 2 * 24
        ja      .no
        test    edx, 1                  ; 15 + 2k: odd
        jz      .no
        lea     rdi, [hpx_keys]
        mov     ecx, 12
        call    hand_lit
        jne     .no
        lea     rdi, [rsi + 12]
        mov     ecx, 2
        call    hex_run
        jc      .no
        cmp     byte [rsi + 14], ' '
        jne     .no
        mov     r8d, 15
.key:   cmp     r8d, edx
        jae     .keys_ok
        lea     rdi, [rsi + r8]
        mov     ebx, 2
        call    hex_value
        jc      .no
        call    key_allowed
        jc      .no
        add     r8d, 2
        jmp     .key
.keys_ok:
        mov     eax, HF_KEYS
        ret
.no:    xor     eax, eax
.ret:   ret

; hand_lit - RSI = the text, RDI = a literal, ECX = its length, at most the
; text's: ZF set when the text begins with it. Preserves RSI, RDI, RDX.
hand_lit:
        push    rsi
        push    rdi
        repe    cmpsb
        pop     rdi
        pop     rsi
        ret

; key_allowed - EAX = a key's byte: CF clear when section 5.1 allows it
; (0x20 to 0x7E, Enter, Backspace, Tab, Esc). Preserves everything.
key_allowed:
        cmp     eax, 0x20
        jb      .ctl
        cmp     eax, 0x7E
        ja      .bad
        clc
        ret
.ctl:   cmp     eax, 0x0D
        je      .ok
        cmp     eax, 0x08
        je      .ok
        cmp     eax, 0x09
        je      .ok
        cmp     eax, 0x1B
        je      .ok
.bad:   stc
        ret
.ok:    clc
        ret

; hex_digit - AL = a byte: AL = its value and CF clear for 0-9 and a-f; CF set
; for any other byte. Preserves everything else.
hex_digit:
        cmp     al, '0'
        jb      .bad
        cmp     al, '9'
        jbe     .dec
        cmp     al, 'a'
        jb      .bad
        cmp     al, 'f'
        ja      .bad
        sub     al, 'a' - 10
        clc
        ret
.dec:   sub     al, '0'
        clc
        ret
.bad:   stc
        ret

; hex_value - RDI = digits, EBX = their count, 1 to 8: EAX = the value and CF
; clear, or CF set at a byte that is not a lowercase digit. Preserves the rest.
hex_value:
        push    rcx
        push    rdx
        xor     edx, edx
        xor     ecx, ecx
.d:     cmp     ecx, ebx
        jae     .done
        mov     al, [rdi + rcx]
        call    hex_digit
        jc      .out
        shl     edx, 4
        movzx   eax, al
        or      edx, eax
        inc     ecx
        jmp     .d
.done:  mov     eax, edx
        clc
.out:   pop     rdx
        pop     rcx
        ret

; hex_run - RDI = digits, ECX = their count: CF set at a byte that is not a
; lowercase digit. Preserves everything but RAX, RCX.
hex_run:
        test    ecx, ecx
        jz      .ok
        mov     al, [rdi + rcx - 1]
        call    hex_digit
        jc      .ret
        dec     ecx
        jmp     hex_run
.ok:    clc
.ret:   ret

; put_hex - RDI = a destination, EAX = a value, ECX = the digits, 1 to 8:
; that many lowercase digits, most significant first; RDI advanced.
; Clobbers RAX, RCX, RDX.
put_hex:
        mov     edx, eax
        push    rcx
.d:     mov     eax, edx
        and     eax, 0x0F
        cmp     al, 10
        jb      .dec
        add     al, 'a' - 10
        jmp     .put
.dec:   add     al, '0'
.put:   mov     [rdi + rcx - 1], al
        shr     edx, 4
        dec     ecx
        jnz     .d
        pop     rcx
        add     rdi, rcx
        ret

; put_esc - AL = a byte of a look row or an app's name, RDI = a destination:
; the byte as it is, or a backslash and two digits (HANDS.md 5.2). DL = the
; lowest byte sent as it is (0x20 for a row, 0x21 for a name). RDI advanced.
; Preserves everything else.
put_esc:
        cmp     al, dl
        jb      .esc
        cmp     al, 0x7E
        ja      .esc
        cmp     al, '\'
        je      .esc
        stosb
        ret
.esc:   push    rax
        push    rcx
        push    rdx
        mov     byte [rdi], '\'
        inc     rdi
        movzx   eax, al
        mov     ecx, 2
        call    put_hex
        pop     rdx
        pop     rcx
        pop     rax
        ret

; put_focus_app - RDI = a destination: " focus app|prompt app NAME|-"
; (HANDS.md 5.2, 5.3). RDI advanced. Clobbers RAX, RCX, RDX, RSI.
put_focus_app:
        lea     rsi, [hw_focus_prompt]
        cmp     dword [app_running], 0
        je      .focus
        cmp     qword [obs_page + OBS_FOCUS], FOCUS_APP
        jne     .focus
        lea     rsi, [hw_focus_app]
.focus: call    str_copy
        lea     rsi, [hw_app]
        call    str_copy
        cmp     dword [app_running], 0
        je      .dash
        lea     rsi, [obs_page + OBS_NAME]
        cmp     byte [rsi], 0
        je      .dash
        mov     ecx, APP_NAME_MAX
        mov     dl, 0x21
.name:  lodsb
        test    al, al
        jz      .ret
        call    put_esc
        dec     ecx
        jnz     .name
.ret:   ret
.dash:  mov     al, '-'
        stosb
        ret

; put_screen - RDI = a destination: " screen CCC RRR". RDI advanced.
; Clobbers RAX, RCX, RDX, RSI.
put_screen:
        lea     rsi, [hw_screen]
        call    str_copy
        mov     eax, [scr_cols]
        mov     ecx, 3
        call    put_hex
        mov     al, ' '
        stosb
        mov     eax, [scr_rows]
        mov     ecx, 3
        call    put_hex
        ret

; hand_facts - HANDS.md 5.3: its line, the record read from the disk at the
; order (seed_record, which reads and never writes), then the linger. Changes
; nothing, lights nothing. Clobbers freely.
hand_facts:
        lea     rdi, [ans_buf]
        lea     rsi, [hw_facts_seed]
        call    str_copy
        cmp     dword [hand_valid], 0
        je      .no_hand
        lea     rsi, [hw_place]
        call    str_copy
        mov     eax, [hand_copy + 32]   ; started: 0 the file, 1 to 3 a place
        lea     rsi, [hw_file]
        test    eax, eax
        jz      .place
        add     al, 'a' - 1
        stosb
        jmp     .placed
.place: call    str_copy
.placed:
        lea     rsi, [hw_try_no]
        cmp     dword [hand_copy + 36], 0
        je      .try
        lea     rsi, [hw_try_yes]
.try:   call    str_copy
        lea     rsi, [hw_sha]
        call    str_copy
        xor     ebx, ebx
        lea     r8, [hand_copy + 48]    ; lea first: [label + reg] is never RIP-relative
.sha:   movzx   eax, byte [r8 + rbx]
        mov     ecx, 2
        call    put_hex
        inc     ebx
        cmp     ebx, 8
        jb      .sha
        jmp     .record
.no_hand:
        lea     rsi, [hw_no_hand]
        call    str_copy
.record:
        push    rdi
        call    seed_record             ; the record, read from the disk at the order (7.6)
        pop     rdi
        jc      .no_record
        lea     rsi, [hw_seq]
        call    str_copy
        mov     rsi, [sd_new]
        mov     eax, [rsi + 12]
        mov     ecx, 8
        call    put_hex
        lea     rsi, [hw_good]
        call    str_copy
        mov     rsi, [sd_new]
        mov     eax, [rsi + 16]         ; 0 to 3: the copy is valid
        test    eax, eax
        jz      .good_file
        call    put_place
        jmp     .state
.good_file:
        lea     rsi, [hw_file]
        call    str_copy
.state: lea     rsi, [hw_state]
        call    str_copy
        mov     rsi, [sd_new]
        mov     eax, [rsi + 20]         ; 0 to 3
        lea     rsi, [hw_st_settled]
        test    eax, eax
        jz      .st
        lea     rsi, [hw_st_try]
        cmp     eax, 1
        je      .st
        lea     rsi, [hw_st_trying]
        cmp     eax, 2
        je      .st
        lea     rsi, [hw_st_failed]
.st:    call    str_copy
        jmp     .screen
.no_record:
        lea     rsi, [hw_no_record]
        call    str_copy
.screen:
        call    put_screen
        call    put_focus_app
        lea     rsi, [hw_hands_on]
        cmp     dword [hands_off], 0
        je      .hands
        lea     rsi, [hw_hands_off]
.hands: call    str_copy
        lea     rsi, [hw_line_none]     ; whose the prompt line is (6.1)
        cmp     dword [line_len], 0
        je      .line
        lea     rsi, [hw_line_owner]
        cmp     dword [line_hands], 0
        je      .line
        lea     rsi, [hw_line_hands]
.line:  call    str_copy
        push    rdi
        call    human_recent
        pop     rdi
        lea     rsi, [hw_human_no]
        test    eax, eax
        jz      .human
        lea     rsi, [hw_human_yes]
.human: call    str_copy
        lea     rsi, [hw_health_none]
        cmp     dword [part_loaded], 0
        je      .health
        lea     rsi, [hw_health_no]
        cmp     dword [health_done], 0
        je      .health
        lea     rsi, [hw_health_yes]
.health:
        call    str_copy
        lea     rsi, [hw_last_none]     ; the NN step 2 would repeat, or --
        cmp     dword [hk_last_valid], 0
        je      .last
        lea     rsi, [hw_last]
        call    str_copy
        mov     eax, [hk_last_nn]
        mov     ecx, 2
        call    put_hex
        jmp     .sealed
.last:  call    str_copy
.sealed:
        call    seal_send
        jmp     hand_linger

; hand_look - HANDS.md 5.2: the screen's cells copied now, between two steps
; of a running app, each from the first of the four surfaces whose region
; holds it, without the block cursor or the arrow; the screen line sent now,
; each row and the end at the next turns' tops (look_step). Clobbers freely.
hand_look:
        mov     ecx, [scr_cols]
        mov     [look_cols], ecx
        mov     eax, LOOK_CELLS
        xor     edx, edx
        div     ecx                     ; the rows the copy can hold
        mov     ecx, [scr_rows]
        cmp     ecx, eax
        jbe     .rows
        mov     ecx, eax
.rows:  mov     [look_rows], ecx
        imul    ecx, [look_cols]
        lea     rdi, [look_copy]
        mov     al, ' '
        rep     stosb
        lea     rbp, [obs_page + OBS_SURF_APP]  ; the last surface first: the first one's cells win
        mov     r11d, 4
.surface:
        xor     r8d, r8d                ; the surface's row
.srow:  cmp     r8, [rbp + SURF_ROWS]
        jae     .next_surface
        mov     rax, [rbp + SURF_ROW0]
        add     rax, r8
        cmp     eax, [look_rows]
        jae     .next_surface
        xor     r9d, r9d                ; its column
.scol:  cmp     r9, [rbp + SURF_COLS]
        jae     .next_row
        mov     rdx, [rbp + SURF_COL0]
        add     rdx, r9
        cmp     edx, [look_cols]
        jae     .next_row
        mov     r10, r8
        imul    r10, [rbp + SURF_COLS]
        add     r10, r9
        add     r10, [rbp + SURF_CELLS]
        movzx   ecx, byte [r10]         ; the surface's cell
        mov     r10d, eax
        imul    r10d, [look_cols]
        add     r10d, edx
        lea     rsi, [look_copy]
        mov     [rsi + r10], cl
        inc     r9
        jmp     .scol
.next_row:
        inc     r8
        jmp     .srow
.next_surface:
        sub     rbp, 64
        dec     r11d
        jnz     .surface
        ; The screen line, from the state now.
        lea     rdi, [ans_buf]
        lea     rsi, [hw_look_screen]
        call    str_copy
        mov     eax, [look_cols]
        mov     ecx, 3
        call    put_hex
        mov     al, ' '
        stosb
        mov     eax, [look_rows]
        mov     ecx, 3
        call    put_hex
        lea     rsi, [hw_cursor]
        call    str_copy
        lea     rbp, [obs_page + OBS_SURF_STRIP]
        mov     r11d, 4
.cursor:
        mov     rax, [rbp + SURF_CURSOR]
        test    eax, 1 << 31
        jnz     .cursor_on
        add     rbp, 64
        dec     r11d
        jnz     .cursor
        mov     al, '-'
        stosb
        jmp     .pointer
.cursor_on:
        mov     r8d, eax
        movzx   eax, ax
        add     rax, [rbp + SURF_COL0]
        mov     ecx, 3
        call    put_hex
        mov     al, ' '
        stosb
        mov     eax, r8d
        shr     eax, 16
        and     eax, 0x7FFF
        add     rax, [rbp + SURF_ROW0]
        mov     ecx, 3
        call    put_hex
.pointer:
        lea     rsi, [hw_pointer]
        call    str_copy
        cmp     qword [obs_page + OBS_PACKETS], 0
        jne     .pointer_on
        mov     al, '-'
        stosb
        jmp     .focus
.pointer_on:
        mov     r8, [obs_page + OBS_PTR_CELL]
        movzx   eax, r8w
        mov     ecx, 3
        call    put_hex
        mov     al, ' '
        stosb
        mov     rax, r8
        shr     rax, 16
        and     eax, 0xFFFF
        mov     ecx, 3
        call    put_hex
.focus:
        call    put_focus_app
        call    seal_send
        mov     dword [look_next], 1    ; row 0 at the next turn's top
        ret

; look_step - at a turn's top while a look goes out (3.1 rule 5): one line,
; the next row or the end; after the end the strip's word (6.6) and the
; linger. Clobbers freely.
look_step:
        mov     ebx, [look_next]
        dec     ebx                     ; the row
        cmp     ebx, [look_rows]
        jae     .end
        inc     dword [look_next]
        lea     rdi, [ans_buf]
        lea     rsi, [hw_look_row]
        call    str_copy
        mov     eax, ebx
        mov     ecx, 3
        call    put_hex
        mov     al, ' '
        stosb
        mov     ecx, [look_cols]
        mov     eax, ebx
        imul    eax, ecx
        lea     rsi, [look_copy]
        add     rsi, rax                ; the row's first cell
.trail: test    ecx, ecx                ; trailing spaces dropped
        jz      .cells
        cmp     byte [rsi + rcx - 1], ' '
        jne     .cells
        dec     ecx
        jmp     .trail
.cells: mov     dl, 0x20
.cell:  test    ecx, ecx
        jz      .send
        lodsb
        call    put_esc
        dec     ecx
        jmp     .cell
.send:  call    seal_send
        ret
.end:
        mov     dword [look_next], 0
        lea     rdi, [ans_buf]
        lea     rsi, [hw_look_end]
        call    str_copy
        mov     eax, [look_rows]
        mov     ecx, 3
        call    put_hex
        call    seal_send
        call    word_until              ; the strip's word, 3,000 ms from the last line
        jmp     hand_linger

; hand_handoff - HANDS.md 8.7: the chooser's handoff from the configuration
; table, once, at the ready line; its 64 bytes kept and judged. Every pointer
; followed is checked to lie below 4 GiB, the identity map's end. Ring 9b
; item 7: the ready line's time, and sd_watch on a valid handoff that says
; try (five_check). Clobbers RAX, RCX, RDX, RSI, RDI, R8, R9.
hand_handoff:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     [sd_ready_tsc], rax     ; the five minutes count from here (5.4)
        mov     dword [sd_watch], 0
        mov     dword [hand_valid], 0
        mov     rax, [system_table]
        test    rax, rax
        jz      .ret
        mov     rcx, [rax + 0x68]       ; NumberOfTableEntries
        mov     rdx, [rax + 0x70]       ; ConfigurationTable
        cmp     rcx, HND_TABLE_MAX
        ja      .ret
        mov     r8, rcx
        imul    r8, r8, 24
        add     r8, rdx
        jc      .ret
        mov     r9, 0x100000000
        cmp     r8, r9
        ja      .ret
        lea     rsi, [hand_guid]
        mov     r8, [rsi]
        mov     r9, [rsi + 8]
.entry: test    rcx, rcx
        jz      .ret
        cmp     [rdx], r8
        jne     .step
        cmp     [rdx + 8], r9
        je      .found
.step:  add     rdx, 24
        dec     rcx
        jmp     .entry
.found: mov     rsi, [rdx + 16]         ; the handoff's page
        mov     rax, 0x100000000 - 64
        cmp     rsi, rax
        ja      .ret
        lea     rdi, [hand_copy]
        mov     ecx, 64
        rep     movsb
        lea     rsi, [hand_copy]        ; valid: mark, version, size, zeros, CRC, fields
        mov     rax, 'GERMHAND'
        cmp     [rsi], rax
        jne     .ret
        cmp     dword [rsi + 8], 1
        jne     .ret
        cmp     dword [rsi + 12], 64
        jne     .ret
        cmp     dword [rsi + 56], 0
        jne     .ret
        mov     eax, 0xFFFFFFFF
        mov     ecx, 60
        call    crc32_update
        not     eax
        cmp     eax, [rsi + 60]
        jne     .ret
        mov     eax, [rsi + 32]         ; started
        cmp     eax, 3
        ja      .ret
        mov     ecx, [rsi + 36]         ; try
        cmp     ecx, 1
        ja      .ret
        jb      .why
        test    eax, eax                ; try 1 only with a place
        jz      .ret
.why:   mov     eax, [rsi + 44]
        dec     eax
        cmp     eax, 8
        ja      .ret
        mov     dword [hand_valid], 1
        cmp     dword [rsi + 36], 1     ; a try: its five minutes are watched
        jne     .ret
        mov     dword [sd_watch], 1
.ret:   ret

; hands_walk - HANDS.md 6.4: the journal from the newest note back to the
; first whose whole text is "hands: off" or "hands: on"; it decides, and with
; neither hands are on. Through nb_read_old: the disk part gets no turn, as in
; molt_scan's walk. Clobbers RAX, RBX, RCX, RSI, RDI.
hands_walk:
        mov     dword [hands_off], 0
        mov     ebx, [nb_count]
.note:  test    ebx, ebx
        jz      .ret
        lea     rdi, [sector_buf]
        call    nb_read_old
        movzx   ecx, word [sector_buf + 8]
        lea     rsi, [sector_buf + NB_TEXT_OFF]
        lea     rdi, [note_hands_off]
        cmp     ecx, 10
        je      .cmp_off
        cmp     ecx, 9
        jne     .older
        lea     rdi, [note_hands_on]
        repe    cmpsb
        je      .ret                    ; hands on
        jmp     .older
.cmp_off:
        repe    cmpsb
        jne     .older
        mov     dword [hands_off], 1
        ret
.older: dec     ebx
        jmp     .note
.ret:   ret

; hands_word - RSI, ECX = a "!" body: ZF set for "hands off" (EAX = 1) or
; "hands on" (EAX = 0). Preserves RSI, RCX.
hands_word:
        push    rsi
        push    rcx
        push    rdi
        cmp     ecx, 9
        jne     .not_off
        lea     rdi, [bang_hands_off]
        repe    cmpsb
        mov     eax, 1
        jmp     .out
.not_off:
        cmp     ecx, 8
        jne     .no
        lea     rdi, [bang_hands_on]
        repe    cmpsb
        mov     eax, 0
        jmp     .out
.no:    or      ecx, 1                  ; ZF clear
.out:   pop     rdi
        pop     rcx
        pop     rsi
        ret

; hands_switch - EAX = 1 "! hands off", 0 "! hands on" (HANDS.md 6.4): the
; note journaled, the state set, one line on the console; finish_line.
hands_switch:
        cmp     dword [hand_typing], 0  ; typed by a human only (HANDS.md 6.3, 6.4)
        jne     hand_refuse
        mov     [hands_off], eax
        lea     rsi, [note_hands_on]
        mov     ecx, 9
        lea     rdx, [msg_hands_on]
        test    eax, eax
        jz      .note
        lea     rsi, [note_hands_off]
        mov     ecx, 10
        lea     rdx, [msg_hands_off]
.note:  call    nb_write
        mov     rsi, rdx
        call    console_puts
        jmp     finish_line

; echo_putc - AL = an echo byte of handle_key's: serial_putc's tee, or while
; hands are off the console alone (HANDS.md 6.8). Preserves everything.
echo_putc:
        cmp     dword [hands_off], 0
        jne     console_putc
        jmp     serial_putc

; --------------------------------------------- ring 9b item 4: keys, the line ---
; keys (HANDS.md 5.1), the repeat (4, step 2), the line's owner (6.1), the
; hands' notes (6.2), the refusals at the words (6.3) and the emptying (6.7).
; A key reaches handle_key by four roads: typed (main_loop, part_loop), a
; human click on the choices row (click_dispatch), the hands (hand_keys, with
; hand_typing set) and a molt order (order_molt, with order_typing set). Only
; the first two are a human's.

; hand_repeat - step 2: the last own answer to a keys order, sent again byte
; for byte (the same text seals the same), nothing done, the word not lit.
hand_repeat:
        lea     rdi, [ans_buf]
        lea     rsi, [hk_last]
        mov     ecx, [hk_last_len]
        rep     movsb
        call    seal_send
        jmp     hand_linger

; hand_keys - an exact keys order that passed section 4's steps (5.1). Its own
; refusal, hand: line, while the prompt line holds the owner's text, whatever
; has the focus. Else each key in turn through handle_key, marked as the
; hands' (hand_typing); before each one, a human byte that came after the
; order began (hand_t0) stops it: owner. A printable handle_key would add to
; a hands' line of HANDS_MAX bytes is not taken (hand_full): full. An Enter
; refused at its word (hand_refuse sets hand_refused): refused, that Enter
; counted. The answer "hand: keys NN TT WHY" is kept for the repeat, lights
; the strip's word, then the linger. Every value that must outlive a key is
; in memory: a key may run an app's code, which keeps nothing but RSP.
; Clobbers freely.
hand_keys:
        cmp     dword [line_len], 0
        je      .mine
        cmp     dword [line_hands], 0
        jne     .mine
        lea     rsi, [msg_h_line]
        jmp     hand_say
.mine:
        lea     rdi, [hl_buf + 12]      ; NN (hand_exact checked every digit)
        mov     ebx, 2
        call    hex_value
        mov     [hk_nn], eax
        mov     eax, [hand_len]         ; "germos keys NN " then two digits a key,
        sub     eax, 15 + 9             ; then the check sum: 1 to 24 keys
        shr     eax, 1
        mov     [hk_n], eax
        xor     r8d, r8d
.decode:
        cmp     r8d, [hk_n]
        jae     .decoded
        lea     rdi, [hl_buf + 15]
        lea     rdi, [rdi + r8 * 2]
        mov     ebx, 2
        call    hex_value
        lea     rdx, [hk_keys]
        mov     [rdx + r8], al
        inc     r8d
        jmp     .decode
.decoded:
        mov     dword [hk_i], 0
        mov     dword [hand_typing], 1
.key:
        mov     eax, [hk_i]
        cmp     eax, [hk_n]
        jae     .all
        mov     rax, [human_tsc]        ; the owner's byte since the order began
        cmp     rax, [hand_t0]
        ja      .owner
        mov     dword [hand_full], 0
        mov     dword [hand_refused], 0
        rdtsc                           ; the key's stamp: when the hands gave it
        shl     rdx, 32
        or      rax, rdx
        mov     [key_stamp], rax
        mov     eax, [hk_i]
        lea     rdx, [hk_keys]
        movzx   ebx, byte [rdx + rax]
        call    handle_key
        cmp     dword [hand_full], 0
        jne     .full                   ; not taken
        inc     dword [hk_i]
        cmp     dword [hand_refused], 0
        jne     .refused                ; taken, and nothing after it
        jmp     .key
.all:   lea     r12, [hw_why_all]
        jmp     .say
.owner: lea     r12, [hw_why_owner]
        jmp     .say
.full:  lea     r12, [hw_why_full]
        jmp     .say
.refused:
        lea     r12, [hw_why_refused]
.say:
        mov     dword [hand_typing], 0
        mov     dword [hand_full], 0
        mov     dword [hand_refused], 0
        lea     rdi, [ans_buf]
        lea     rsi, [hw_keys]
        call    str_copy
        mov     eax, [hk_nn]
        mov     ecx, 2
        call    put_hex
        mov     al, ' '
        stosb
        mov     eax, [hk_i]
        mov     ecx, 2
        call    put_hex
        mov     al, ' '
        stosb
        mov     rsi, r12
        call    str_copy
        lea     rsi, [ans_buf]          ; kept for the repeat: the text, its NN
        mov     rcx, rdi
        sub     rcx, rsi
        mov     [hk_last_len], ecx
        push    rdi
        lea     rdi, [hk_last]
        rep     movsb
        pop     rdi
        mov     eax, [hk_nn]
        mov     [hk_last_nn], eax
        mov     dword [hk_last_valid], 1
        call    seal_send
        call    word_until              ; GermOS's own answer (6.6): the word, 3,000 ms from its last line
        jmp     hand_linger

; hand_refuse - a key of the hands' met a word of 6.3 where it acts:
; "not by Claude's hands" on the console, one more error on the strip,
; nothing journaled, nothing else done; the keys order stops with refused.
; Jumped to from the word's routine, so finish_line's ret is the caller's.
hand_refuse:
        mov     dword [hand_refused], 1
        lea     rsi, [msg_not_by_hands]
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; word_until - after the last line of GermOS's own answer: the strip's word
; until HND_WORD_MS from now (6.6). The glass core paints the strip once a
; frame, so a look or a picture finds it from the next frame on (ruling 67;
; ruling 72 took out item 4's wait for it). Clobbers RAX, RCX, RDX.
word_until:
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, HND_WORD_MS
        add     rax, rcx
        mov     [hand_word_until], rax
        ret

; line_is_hands - EAX = 1 when the line is the owner's and begins with the 7
; bytes "hands: " (6.2), else 0. Preserves everything else.
line_is_hands:
        xor     eax, eax
        cmp     dword [line_len], 7
        jb      .no
        cmp     dword [line_hands], 0
        jne     .no
        cmp     dword [line_buf], 'hand'
        jne     .no
        cmp     word [line_buf + 4], 's:'
        jne     .no
        cmp     byte [line_buf + 6], ' '
        jne     .no
        mov     eax, 1
.no:    ret

; hands_typed - at Enter, before notebook_append: a line that is the hands'
; gets the 13 bytes "hands: typed " in front (6.2). It holds at most
; HANDS_MAX bytes (handle_key's cap), so the note fits NOTE_MAX; a longer one
; is cut there, never journaled bare. Preserves everything.
hands_typed:
        cmp     dword [line_len], 0
        je      .ret
        cmp     dword [line_hands], 0
        je      .ret
        push    rax
        push    rcx
        push    rdx
        push    rsi
        push    rdi
        mov     ecx, [line_len]
        cmp     ecx, HANDS_MAX
        jbe     .len
        mov     ecx, HANDS_MAX
.len:   lea     eax, [rcx + HANDS_TYPED_LEN]
        mov     [line_len], eax
        lea     rsi, [line_buf]         ; moved up, from the last byte down, by
.move:  test    ecx, ecx                ; hand: no std, which an interrupt would
        jz      .moved                  ; meet with DF set
        dec     ecx
        mov     dl, [rsi + rcx]
        mov     [rsi + rcx + HANDS_TYPED_LEN], dl
        jmp     .move
.moved: lea     rsi, [note_hands_typed]
        lea     rdi, [line_buf]
        mov     ecx, HANDS_TYPED_LEN
        rep     movsb
        pop     rdi
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rax
.ret:   ret

; line_empty - HANDS.md 6.7: the prompt line emptied, over all its rows, in
; one go; for a human key on the hands' line and for a molt order. L =
; line_len, C = con_cols, E = the cursor's cell counted row by row from the
; conversation's top left. P = E - L, the line's first cell, since nothing
; is drawn between a prompt and its Enter but the line's echo, across wrapped
; rows and after any scroll it made. The bounds: P below 0 (the start
; scrolled off the top of a panel too small for the line) is prompt_min; P is
; never past E. So only cells from P to E, on the screen and never beyond the
; cursor, are touched, whatever L says. They become spaces and their rows go
; dirty; nothing scrolls back. The cursor goes to P and is drawn; line_len 0,
; the line no one's; one photon_mark. Then exactly L bytes of 0x08 to the
; UART alone, not through the tee (serial_putc also draws, and console_putc's
; Backspace never leaves column 0); none while hands are off (6.8). With L = 0
; nothing at all is done, as order_molt's old loop did nothing. Preserves
; everything.
line_empty:
        push    rax
        push    rbx
        push    rcx
        push    rdx
        push    rsi
        push    r8
        push    r9
        mov     r8d, [line_len]
        test    r8d, r8d
        jz      .out
        mov     r9d, [cur_row]          ; the cursor's row: the last one touched
        mov     eax, r9d
        imul    eax, [con_cols]
        add     eax, [cur_col]          ; E
        mov     ecx, [prompt_min]
        cmp     eax, r8d
        jb      .p_cap                  ; P below 0
        mov     ecx, eax
        sub     ecx, r8d                ; P = E - L
.p_cap: cmp     ecx, eax
        jbe     .p_known
        mov     ecx, eax                ; never past the cursor
.p_known:
        call    erase_cursor
        lea     rsi, [shadow]
        mov     edx, ecx
.cell:  cmp     edx, eax
        jae     .cells_done
        mov     byte [rsi + rdx], CHAR_SPACE
        inc     edx
        jmp     .cell
.cells_done:
        mov     eax, ecx                ; P's row and column
        xor     edx, edx
        div     dword [con_cols]
        mov     ebx, eax
.dirty: cmp     ebx, r9d                ; every row from P's to the cursor's
        ja      .dirty_done
        call    conv_dirty_row
        inc     ebx
        jmp     .dirty
.dirty_done:
        mov     [cur_row], eax
        mov     [cur_col], edx
        call    draw_cursor
        mov     dword [line_len], 0
        mov     dword [line_hands], 0
        call    photon_mark
        cmp     dword [hands_off], 0
        jne     .out
.bs:    mov     dx, COM1_LSR
.wait:  in      al, dx
        test    al, 0x20                ; transmit holding register empty
        jz      .wait
        mov     dx, COM1
        mov     al, 8
        out     dx, al
        dec     r8d
        jnz     .bs
.out:   pop     r9
        pop     r8
        pop     rsi
        pop     rdx
        pop     rcx
        pop     rbx
        pop     rax
        ret

; ------------------------------------------- ring 9b item 7: the seed's side ---
; HANDS.md 5.3's record, 5.4's seed orders, 7.5's bound and the five minutes.
; The disk is reached through disk_gate alone, the HP's road with both parts
; live, never ahci_rw: seed_read for every read, and seed_write, the one
; routine that writes a sector, for every write; the keep's flush is
; disk_gate's GATE_FLUSH, the old driver's FLUSH CACHE EXT (0xEA). Every
; buffer given to disk_gate here is flush_buf or one of the sd_ buffers, each
; at a multiple of 16 in BSS: even, as the port's PRDT needs (loader.asm's
; ahci_cmd hands the address straight to it).

%define SEED_CAP        1048064         ; 7.2, 7.3: a seed's bytes at most (2,047 sectors)
%define SEED_RESERVED   8192            ; 7.1: the reserved sectors; every sector 7.5 names lies below
%define SEED_COPY0      1024            ; 7.1: the record's two copies
%define SEED_COPY1      1032
%define SEED_PLACE0     2048            ; place p's header at partition sector p * 2048, p 1 to 3
%define SEED_PLACES_END 8192
%define SEED_KEEP_MS    300000          ; 5.4: the five minutes

; seed_record - HANDS.md 7.6, read afresh for every facts and seed order: CF
; clear when the record is usable, with sd_new the newest copy's buffer and
; sd_new_idx its number (7.2: the valid one with the greater seq, copy 0 on
; equal seqs); CF set when it is not. Usable: the handoff valid (8.7) and
; naming its partition (a first LBA not 0; at least SEED_RESERVED sectors, so
; every sector 7.5 names lies inside it; its end on the disk, so below 2^32
; and every index after this fits 32 bits, compared unsigned), partition
; sector 0 read and passing 7.1's check against that first LBA and length,
; and one copy valid. A held chooser's handoff (first LBA and length 0) stops
; before any read, so no copy is ever read then (7.6). Reads only, through
; seed_read. Clobbers RAX, RBX, RCX, RDX, RSI, RDI, R8.
seed_record:
        xor     eax, eax
        mov     [sd_ok], eax
        mov     [sd_first], eax
        mov     [sd_len], eax
        cmp     dword [hand_valid], 0
        je      .no
        mov     rax, [hand_copy + 16]   ; the partition's first LBA, 64 bits
        mov     rcx, [hand_copy + 24]   ; its length in sectors, 64 bits
        test    rax, rax
        jz      .no
        cmp     rcx, SEED_RESERVED
        jb      .no
        mov     rdx, rax
        add     rdx, rcx
        jc      .no
        mov     r8d, [ahci_sectors]
        cmp     rdx, r8
        ja      .no
        mov     [sd_first], eax
        mov     [sd_len], ecx
        xor     ebx, ebx                ; partition sector 0 (7.1)
        lea     rdi, [sd_buf]
        call    seed_read
        jc      .no
        lea     rsi, [sd_buf]
        cmp     word [rsi + 510], 0xAA55
        jne     .no
        mov     rax, 'FAT32   '
        cmp     [rsi + 82], rax
        jne     .no
        cmp     word [rsi + 11], 512    ; bytes per sector
        jne     .no
        cmp     word [rsi + 14], SEED_RESERVED
        jne     .no
        mov     eax, [sd_first]
        cmp     [rsi + 28], eax         ; hidden sectors: the first LBA
        jne     .no
        mov     eax, [sd_len]
        cmp     [rsi + 32], eax         ; total sectors: the length
        jne     .no
        mov     ebx, SEED_COPY0
        lea     rdi, [sd_copy0]
        call    seed_read
        jc      .no
        mov     ebx, SEED_COPY1
        lea     rdi, [sd_copy1]
        call    seed_read
        jc      .no
        lea     rsi, [sd_copy0]
        call    srec_valid
        setnc   r8b                     ; copy 0 valid
        lea     rsi, [sd_copy1]
        call    srec_valid
        jc      .only0
        test    r8b, r8b
        jz      .new1
        mov     eax, [sd_copy1 + 12]
        cmp     eax, [sd_copy0 + 12]
        ja      .new1                   ; equal seqs: copy 0
.new0:  lea     rax, [sd_copy0]
        xor     ecx, ecx
        jmp     .have
.only0: test    r8b, r8b
        jz      .no
        jmp     .new0
.new1:  lea     rax, [sd_copy1]
        mov     ecx, 1
.have:  mov     [sd_new], rax
        mov     [sd_new_idx], ecx
        mov     dword [sd_ok], 1
        clc
        ret
.no:    xor     eax, eax
        mov     [sd_ok], eax
        mov     [sd_first], eax
        mov     [sd_len], eax
        stc
        ret

; srec_valid - RSI = 512 bytes: CF clear when they are a valid record copy
; (HANDS.md 7.2): its mark, version 1, seq not 0, good and state 0 to 3, bytes
; 64 to 507 zero, its CRC; settled with the try's fields all zero, the other
; states with a try place 1 to 3 that is not the good one and a try length 1
; to SEED_CAP. Every field compared unsigned. CF set when not. Preserves
; every register but the flags.
srec_valid:
        push    rax
        push    rcx
        push    rdi
        mov     rax, 'GERMSEED'
        cmp     [rsi], rax
        jne     .no
        cmp     dword [rsi + 8], 1
        jne     .no
        cmp     dword [rsi + 12], 0
        je      .no
        cmp     dword [rsi + 16], 3
        ja      .no
        cmp     dword [rsi + 20], 3
        ja      .no
        lea     rdi, [rsi + 64]
        mov     ecx, 444
        xor     eax, eax
        repe    scasb
        jne     .no
        mov     eax, 0xFFFFFFFF
        mov     ecx, 508
        call    crc32_update            ; preserves RSI
        not     eax
        cmp     eax, [rsi + 508]
        jne     .no
        cmp     dword [rsi + 20], 0
        jne     .try
        lea     rdi, [rsi + 24]         ; settled: try place, length and SHA-256 zero
        mov     ecx, 40
        xor     eax, eax
        repe    scasb
        jne     .no
        jmp     .yes
.try:   mov     eax, [rsi + 24]
        dec     eax
        cmp     eax, 2
        ja      .no                     ; a try place 1 to 3
        inc     eax
        cmp     eax, [rsi + 16]
        je      .no                     ; not the good one
        mov     eax, [rsi + 28]
        dec     eax
        cmp     eax, SEED_CAP - 1
        ja      .no                     ; a try length 1 to SEED_CAP
.yes:   clc
        jmp     .out
.no:    stc
.out:   pop     rdi
        pop     rcx
        pop     rax
        ret

; seed_read - EBX = a sector of the partition seed_record named, RDI = 512
; bytes at an even address: read there through disk_gate, which returns only
; on success (a failed read is the old driver's named ERR: line and a halt,
; 7.5, 7.6). CF set and nothing read when no partition is named, EBX is not
; below its length (unsigned) or the buffer is odd. Preserves every register
; but the flags.
seed_read:
        cmp     dword [sd_len], 0
        je      .no
        cmp     ebx, [sd_len]
        jae     .no
        test    edi, 1
        jnz     .no
        push    rax
        push    rbx
        add     ebx, [sd_first]
        jc      .carry                  ; never: seed_record held the partition's end to the disk
        mov     eax, VBLK_T_IN
        call    disk_gate
        pop     rbx
        pop     rax
        clc
        ret
.carry: pop     rbx
        pop     rax
.no:    stc
        ret

; seed_write - EBX = a partition sector, RSI = its 512 bytes at an even
; address. THE ONE ROUTINE THAT WRITES TO THE DISK for the seed's side (7.5).
; It refuses, CF set and nothing written, unless the record was found usable
; at this order (sd_ok: a valid handoff, partition sector 0 checked against
; its first LBA and length, a valid copy), EBX is below the partition's
; length and one of 7.5's sectors (1,024, 1,032, 2,048 to 8,191), and, 8.4,
; it is not the newest copy, nor in the good place, nor in the place this
; seed was started from. Every comparison unsigned. Then disk_gate writes it
; at the partition's first LBA + EBX, reads it back from the disk into
; sd_back, another buffer, and the two are compared byte for byte: CF clear
; when they are the same, CF set when not (seed: disk). Preserves every
; register but RAX, RDX, RDI and the flags.
seed_write:
        cmp     dword [sd_ok], 0
        je      .no
        test    esi, 1
        jnz     .no
        cmp     ebx, [sd_len]
        jae     .no
        cmp     ebx, SEED_COPY0
        je      .copy
        cmp     ebx, SEED_COPY1
        je      .copy
        mov     eax, ebx
        sub     eax, SEED_PLACE0
        cmp     eax, SEED_PLACES_END - SEED_PLACE0
        jae     .no                     ; below 2,048 wraps far past it
        shr     eax, 11
        inc     eax                     ; its place, 1 to 3
        mov     rdx, [sd_new]
        cmp     eax, [rdx + 16]
        je      .no                     ; the good place
        cmp     eax, [hand_copy + 32]
        je      .no                     ; the place this seed runs from
        jmp     .go
.copy:  mov     eax, [sd_new_idx]       ; 0 or 1
        lea     eax, [SEED_COPY0 + rax * 8]
        cmp     ebx, eax
        je      .no                     ; the newest copy
.go:    mov     eax, ebx
        add     eax, [sd_first]
        jc      .no
        push    rbx
        push    rcx
        push    rsi
        mov     ebx, eax
        mov     rdi, rsi
        mov     eax, VBLK_T_OUT
        call    disk_gate
        lea     rdi, [sd_back]          ; read back from the disk, into another buffer
        mov     eax, VBLK_T_IN
        call    disk_gate
        mov     ecx, 64
        repe    cmpsq                   ; the bytes written against the bytes read
        pop     rsi
        pop     rcx
        pop     rbx
        jne     .no
        clc
        ret
.no:    stc
        ret

; seed_rec_write - EAX = seq, EBX = good, ECX = state, EDX = try place, R8D =
; try length, R9 = the try's SHA-256, or 0 for zeros: the record (7.2) made
; in sd_rec and held valid before anything is written (so seq 0, one more
; than ffffffff, is never written), then written by seed_write to the copy
; that is not the newest, and read back: CF clear only when the copy read
; (sd_back) is valid and byte for byte sd_rec. Clobbers RAX, RBX, RCX, RDX,
; RSI, RDI, R8, R9, R10.
seed_rec_write:
        mov     r10d, eax
        push    rcx
        lea     rdi, [sd_rec]
        xor     eax, eax
        mov     ecx, 64
        rep     stosq
        pop     rcx
        lea     rdi, [sd_rec]
        mov     rax, 'GERMSEED'
        mov     [rdi], rax
        mov     dword [rdi + 8], 1
        mov     [rdi + 12], r10d
        mov     [rdi + 16], ebx
        mov     [rdi + 20], ecx
        mov     [rdi + 24], edx
        mov     [rdi + 28], r8d
        test    r9, r9
        jz      .crc
        mov     rsi, r9
        add     rdi, 32
        mov     ecx, 4
        rep     movsq
.crc:   lea     rsi, [sd_rec]
        mov     eax, 0xFFFFFFFF
        mov     ecx, 508
        call    crc32_update
        not     eax
        mov     [sd_rec + 508], eax
        call    srec_valid              ; RSI = sd_rec
        jc      .no
        mov     ebx, SEED_COPY1         ; the copy that is not the newest
        cmp     dword [sd_new_idx], 0
        je      .write
        mov     ebx, SEED_COPY0
.write: call    seed_write
        jc      .no
        lea     rsi, [sd_back]
        call    srec_valid              ; the copy read back: valid too
        jc      .no
        clc
        ret
.no:    stc
        ret

; seed_hash - the SHA-256 of the upload's first sd_up_len bytes, read back
; from the disk sector by sector (seed_read into sd_buf) from the place's
; partition sector header + 1 on, into sd_found. FIPS 180-4 by the loader's
; sha256_block on sha_state, streamed: every whole 64-byte block as it is
; read, then the last bytes padded here (0x80, zeros, the length in bits).
; CF set when a read was refused (never: the place lies inside the
; partition). Clobbers RAX, RBX, RCX, RDX, RSI, RDI, R8-R11.
seed_hash:
        push    r12
        push    r13
        push    r14
        push    r15
        lea     rsi, [sha_init]
        lea     rdi, [sha_state]
        mov     ecx, 8
        rep     movsd
        mov     r12d, [sd_up_place]
        shl     r12d, 11
        inc     r12d                    ; the seed's sector 0
        mov     r13d, [sd_up_len]       ; bytes still to hash, 1 to SEED_CAP
.sector:
        mov     ebx, r12d
        lea     rdi, [sd_buf]
        call    seed_read
        jc      .refused
        lea     r15, [sd_buf]
        mov     r14d, 8                 ; this sector's whole blocks
        cmp     r13d, 512
        jae     .block
        mov     r14d, r13d
        shr     r14d, 6
.block: test    r14d, r14d
        jz      .sector_done
        mov     rsi, r15
        call    sha256_block            ; keeps RBX, RBP, RDX, R12-R15
        add     r15, 64
        sub     r13d, 64
        dec     r14d
        jmp     .block
.sector_done:
        test    r13d, r13d
        jz      .tail
        lea     rax, [sd_buf + 512]
        cmp     r15, rax
        jne     .tail                   ; the last bytes lie in this sector, at R15
        inc     r12d
        jmp     .sector
.tail:                                  ; R13D bytes, 0 to 63, at R15
        lea     rdi, [sd_tail]
        xor     eax, eax
        mov     ecx, 16
        rep     stosq
        lea     rdi, [sd_tail]
        mov     rsi, r15
        mov     ecx, r13d
        rep     movsb
        mov     byte [rdi], 0x80
        mov     eax, [sd_up_len]
        shl     rax, 3
        bswap   rax
        mov     edx, 64
        cmp     r13d, 56
        jb      .one
        mov     edx, 128
.one:   lea     rdi, [sd_tail]
        mov     [rdi + rdx - 8], rax
        lea     rsi, [sd_tail]
        call    sha256_block
        cmp     edx, 64
        je      .digest
        lea     rsi, [sd_tail + 64]
        call    sha256_block
.digest:
        lea     rsi, [sha_state]
        lea     rdi, [sd_found]
        mov     ecx, 8
.out:   lodsd
        bswap   eax
        stosd
        dec     ecx
        jnz     .out
        clc
        jmp     .ret
.refused:
        stc
.ret:   pop     r15
        pop     r14
        pop     r13
        pop     r12
        ret

; hex_bytes - RSI = 2 x ECX lowercase digits (hand_exact checked them), RDI =
; ECX bytes: each pair one byte, its first digit high. Clobbers RAX, RCX,
; RDX, RSI, RDI.
hex_bytes:
        test    ecx, ecx
        jz      .ret
        lodsb
        call    hex_digit
        mov     dl, al
        shl     dl, 4
        lodsb
        call    hex_digit
        or      al, dl
        stosb
        dec     ecx
        jmp     hex_bytes
.ret:   ret

; put_place - EAX = a place, 1 to 3: its letter at RDI, advanced.
put_place:
        add     al, 'a' - 1
        stosb
        ret

; put_sha16 - RSI = a SHA-256: its first 8 bytes as 16 digits at RDI,
; advanced. Clobbers RAX, RCX, RDX.
put_sha16:
        push    rbx
        xor     ebx, ebx
.b:     movzx   eax, byte [rsi + rbx]
        mov     ecx, 2
        call    put_hex
        inc     ebx
        cmp     ebx, 8
        jb      .b
        pop     rbx
        ret

; seed_own - RDI = the end of an own answer's text at ans_buf: sealed and
; sent, the strip's word lit (6.6), then the linger.
seed_own:
        call    seal_send
        call    word_until
        jmp     hand_linger

seed_not_now:
        lea     rsi, [msg_seed_not_now]
        jmp     hand_say
seed_order:
        lea     rsi, [msg_seed_order]
        jmp     hand_say
seed_disk:
        lea     rsi, [msg_seed_disk]
        jmp     hand_say

; seed_begin - HANDS.md 5.4, "germos seed begin LLLLLLLL SHA", the record
; usable and sd_new its newest copy. Its refusals: seed: not now (the newest
; is try), seed: size (0, or past SEED_CAP, unsigned), seed: disk. The place:
; the first of a, b, c that is neither the good place nor the place this seed
; was started from. The upload is replaced: 512 zero bytes over the place's
; header, then its place, length, sector count and SHA-256 kept, not ended.
; "seed: begin P SSSS". Clobbers freely.
seed_begin:
        mov     rsi, [sd_new]
        cmp     dword [rsi + 20], 1
        je      seed_not_now            ; the newest's state is try
        lea     rdi, [hl_buf + 18]      ; LLLLLLLL
        mov     ebx, 8
        call    hex_value
        test    eax, eax
        jz      .size
        cmp     eax, SEED_CAP
        ja      .size                   ; 80000001 and ffffffff too
        mov     r12d, eax
        mov     rsi, [sd_new]
        mov     r8d, [rsi + 16]         ; the good place
        mov     r9d, [hand_copy + 32]   ; the place this seed was started from
        mov     r13d, 1
.place: cmp     r13d, r8d
        je      .next
        cmp     r13d, r9d
        jne     .have
.next:  inc     r13d
        cmp     r13d, 3
        jbe     .place
        jmp     seed_disk               ; never: two of the three are left out at most
.have:  mov     dword [sd_up_valid], 0  ; the old upload is gone from here on
        lea     rdi, [sd_buf]
        xor     eax, eax
        mov     ecx, 64
        rep     stosq
        mov     ebx, r13d
        shl     ebx, 11                 ; its header: partition sector p * 2048
        lea     rsi, [sd_buf]
        call    seed_write
        jc      seed_disk
        mov     [sd_up_place], r13d
        mov     [sd_up_len], r12d
        lea     eax, [r12 + 511]
        shr     eax, 9
        mov     [sd_up_n], eax          ; 1 to 2,047
        lea     rsi, [hl_buf + 27]      ; its SHA-256, 64 digits
        lea     rdi, [sd_up_sha]
        mov     ecx, 32
        call    hex_bytes
        mov     dword [sd_up_ended], 0
        mov     dword [sd_up_valid], 1
        lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_begin]
        call    str_copy
        mov     eax, r13d
        call    put_place
        mov     al, ' '
        stosb
        mov     eax, [sd_up_n]
        mov     ecx, 4
        call    put_hex
        jmp     seed_own
.size:  lea     rsi, [msg_seed_size]
        jmp     hand_say

; seed_put - "germos seed put IIII DATA": seed: order with no upload, an
; ended one, or IIII not below its sector count (unsigned); seed: disk. The
; 512 bytes written to the place's partition sector header + 1 + IIII, read
; back. "seed: put IIII". Clobbers freely.
seed_put:
        cmp     dword [sd_up_valid], 0
        je      seed_order
        cmp     dword [sd_up_ended], 0
        jne     seed_order
        lea     rdi, [hl_buf + 16]      ; IIII
        mov     ebx, 4
        call    hex_value
        cmp     eax, [sd_up_n]
        jae     seed_order              ; 8000 and ffff too
        mov     r12d, eax
        lea     rsi, [hl_buf + 21]      ; DATA, 1,024 digits
        lea     rdi, [sd_buf]
        mov     ecx, 512
        call    hex_bytes
        mov     ebx, [sd_up_place]
        shl     ebx, 11
        lea     ebx, [rbx + r12 + 1]    ; header + 1 + IIII, at most p * 2048 + 2047
        lea     rsi, [sd_buf]
        call    seed_write
        jc      seed_disk
        lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_put]
        call    str_copy
        mov     eax, r12d
        mov     ecx, 4
        call    put_hex
        jmp     seed_own

; seed_end - "germos seed end": seed: order with no upload; seed: disk. An
; ended upload gets its seed end's answer again, byte for byte, nothing of the
; place read or written. Else the place's seed sectors read back from the
; disk (seed_hash): the SHA-256 of the first length bytes equal to the
; upload's, the header (7.3) written and read back, the upload ended, "seed:
; end P SHA16"; not equal, "seed: wrong SHA16" with the sum found, the header
; still zero, the upload open. Clobbers freely.
seed_end:
        cmp     dword [sd_up_valid], 0
        je      seed_order
        cmp     dword [sd_up_ended], 0
        jne     .again
        call    seed_hash
        jc      seed_disk
        lea     rsi, [sd_found]
        lea     rdi, [sd_up_sha]
        mov     ecx, 4
        repe    cmpsq
        jne     .wrong
        lea     rdi, [sd_buf]           ; the header
        xor     eax, eax
        mov     ecx, 64
        rep     stosq
        lea     rdi, [sd_buf]
        mov     rax, 'GERMPLAC'
        mov     [rdi], rax
        mov     dword [rdi + 8], 1
        mov     eax, [sd_up_place]
        mov     [rdi + 12], eax
        mov     eax, [sd_up_len]
        mov     [rdi + 16], eax
        lea     rsi, [sd_up_sha]
        add     rdi, 32
        mov     ecx, 4
        rep     movsq
        lea     rsi, [sd_buf]
        mov     eax, 0xFFFFFFFF
        mov     ecx, 508
        call    crc32_update
        not     eax
        mov     [sd_buf + 508], eax
        mov     ebx, [sd_up_place]
        shl     ebx, 11
        lea     rsi, [sd_buf]
        call    seed_write
        jc      seed_disk
        mov     dword [sd_up_ended], 1
        lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_end]
        call    str_copy
        mov     eax, [sd_up_place]
        call    put_place
        mov     al, ' '
        stosb
        lea     rsi, [sd_up_sha]
        call    put_sha16
        lea     rsi, [ans_buf]          ; kept for a seed end sent again
        mov     rcx, rdi
        sub     rcx, rsi
        mov     [sd_end_len], ecx
        push    rdi
        lea     rdi, [sd_end_ans]
        rep     movsb
        pop     rdi
        jmp     seed_own
.wrong: lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_wrong]
        call    str_copy
        lea     rsi, [sd_found]
        call    put_sha16
        jmp     seed_own
.again: lea     rdi, [ans_buf]          ; the first answer again; a repeat lights nothing
        lea     rsi, [sd_end_ans]
        mov     ecx, [sd_end_len]
        rep     movsb
        call    seal_send
        jmp     hand_linger

; seed_try - "germos seed try", its refusals in 5.4's order: hand: line (the
; owner's line, 6.1), seed: order (no ended upload), seed: not now (the
; newest neither settled nor failed, or a restart pending), seed: not healthy
; yet (a part loaded, its health mark not taken), seed: disk. The record: seq
; + 1, state try, the good place unchanged, the upload's place, length and
; SHA-256, to the copy that is not the newest, read back. "seed: try P
; SSSSSSSS", then germos restart's road from its step 1 (restart_road). The
; reset flushes the disk's cache first (order_do_reset). Clobbers freely.
seed_try:
        cmp     dword [line_len], 0
        je      .line_ok
        cmp     dword [line_hands], 0
        je      .line
.line_ok:
        cmp     dword [sd_up_valid], 0
        je      seed_order
        cmp     dword [sd_up_ended], 0
        je      seed_order
        mov     rsi, [sd_new]
        mov     eax, [rsi + 20]
        test    eax, eax
        jz      .state_ok               ; settled
        cmp     eax, 3
        jne     seed_not_now            ; try or trying
.state_ok:
        cmp     dword [restart_pending], 0
        jne     seed_not_now
        cmp     dword [part_loaded], 0
        je      .healthy
        cmp     dword [health_done], 0
        je      .unhealthy
.healthy:
        mov     rsi, [sd_new]
        mov     eax, [rsi + 12]
        inc     eax                     ; ffffffff + 1 = 0: not valid, never written
        mov     ebx, [rsi + 16]
        mov     ecx, 1                  ; try
        mov     edx, [sd_up_place]
        mov     r8d, [sd_up_len]
        lea     r9, [sd_up_sha]
        call    seed_rec_write
        jc      seed_disk
        lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_try]
        call    str_copy
        mov     eax, [sd_up_place]
        call    put_place
        mov     al, ' '
        stosb
        mov     eax, [sd_rec + 12]
        mov     ecx, 8
        call    put_hex
        call    seal_send
        call    word_until
        call    restart_road
        jmp     hand_linger
.line:  lea     rsi, [msg_h_line]
        jmp     hand_say
.unhealthy:
        lea     rsi, [msg_seed_unhealthy]
        jmp     hand_say

; seed_keep - "germos seed keep SSSSSSSS": seed: not now unless the handoff
; says try, the newest is trying, its try place is the place this seed was
; started from and its seq is SSSSSSSS; seed: disk. The record: seq + 1,
; settled, the good place the try's, the try's fields zero, to the copy that
; is not the newest, read back; then the disk's cache flushed by disk_gate's
; GATE_FLUSH (the old driver's 0xEA, never a part's), and only then "seed:
; kept P SSSSSSSS". The five minutes end for this boot. Clobbers freely.
seed_keep:
        cmp     dword [hand_copy + 36], 1
        jne     seed_not_now            ; the handoff does not say try
        mov     rsi, [sd_new]
        cmp     dword [rsi + 20], 2
        jne     seed_not_now            ; not trying
        mov     eax, [hand_copy + 32]
        cmp     [rsi + 24], eax
        jne     seed_not_now            ; another place's try
        lea     rdi, [hl_buf + 17]      ; SSSSSSSS
        mov     ebx, 8
        call    hex_value
        mov     rsi, [sd_new]
        cmp     eax, [rsi + 12]
        jne     seed_not_now            ; another seq
        inc     eax                     ; ffffffff + 1 = 0: not valid, never written
        mov     ebx, [rsi + 24]         ; the good place: the try's
        xor     ecx, ecx                ; settled
        xor     edx, edx
        xor     r8d, r8d
        xor     r9d, r9d
        call    seed_rec_write
        jc      seed_disk
        mov     eax, GATE_FLUSH         ; flushed before it is said (ruling 25)
        xor     ebx, ebx
        lea     rdi, [flush_buf]
        call    disk_gate
        mov     dword [sd_kept], 1
        lea     rdi, [ans_buf]
        lea     rsi, [hw_seed_kept]
        call    str_copy
        mov     eax, [sd_rec + 16]
        call    put_place
        mov     al, ' '
        stosb
        mov     eax, [sd_rec + 12]
        mov     ecx, 8
        call    put_hex
        jmp     seed_own

; five_check - HANDS.md 5.4, the five minutes, at the top of every main-loop
; and part-loop turn. Only on a boot whose handoff says try (sd_watch) and
; whose seed has not been kept: once SEED_KEEP_MS have passed since the ready
; line, at the first turn with no sitting, no restart pending, the prompt line
; not the owner's, no human byte in the last 5,000 ms and no look going out,
; "seed: not kept" sealed, then germos restart's road from its step 1 without
; its refusals (restart_road). On a boot without orders order_poll does not
; run, so the reset's time is watched here then. Clobbers freely.
five_check:
        cmp     dword [sd_watch], 0
        je      .ret
        cmp     dword [sd_kept], 0
        jne     .ret
        cmp     dword [sd_five], 0
        jne     .fired
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        sub     rax, [sd_ready_tsc]
        mov     rcx, [tsc_per_ms]
        imul    rcx, rcx, SEED_KEEP_MS
        cmp     rax, rcx
        jb      .ret
        cmp     dword [trial_active], 0
        jne     .ret
        cmp     dword [restart_pending], 0
        jne     .ret
        cmp     dword [look_next], 0
        jne     .ret
        cmp     dword [line_len], 0
        je      .line_ok
        cmp     dword [line_hands], 0
        je      .ret                    ; the owner's line
.line_ok:
        call    human_recent
        test    eax, eax
        jnz     .ret
        mov     dword [sd_five], 1
        lea     rdi, [ans_buf]
        lea     rsi, [msg_seed_not_kept]
        call    str_copy
        call    seal_send
        jmp     restart_road
.fired:
        cmp     dword [orders_on], 0
        jne     .ret                    ; order_poll makes the reset
        cmp     dword [restart_pending], 0
        je      .ret
        rdtsc
        shl     rdx, 32
        or      rax, rdx
        cmp     rax, [restart_at]
        jae     order_do_reset
.ret:   ret

msg_seed_not_now:       db 'seed: not now', 0
msg_seed_order:         db 'seed: order', 0
msg_seed_disk:          db 'seed: disk', 0
msg_seed_size:          db 'seed: size', 0
msg_seed_unhealthy:     db 'seed: not healthy yet', 0
msg_seed_not_kept:      db 'seed: not kept', 0
hw_seed_begin:          db 'seed: begin ', 0
hw_seed_put:            db 'seed: put ', 0
hw_seed_end:            db 'seed: end ', 0
hw_seed_wrong:          db 'seed: wrong ', 0
hw_seed_try:            db 'seed: try ', 0
hw_seed_kept:           db 'seed: kept ', 0
hw_seq:                 db ' seq ', 0
hw_good:                db ' good ', 0
hw_state:               db ' state ', 0
hw_st_settled:          db 'settled', 0
hw_st_try:              db 'try', 0
hw_st_trying:           db 'trying', 0
hw_st_failed:           db 'failed', 0

hpx_keys:               db 'germos keys ', 0
hpx_look:               db 'germos look ', 0
hpx_facts:              db 'germos facts ', 0
hpx_seed:               db 'germos seed ', 0
hf_end:                 db 'germos seed end'
hf_try:                 db 'germos seed try'
hf_keep:                db 'germos seed keep '
hf_begin:               db 'germos seed begin '
hf_put:                 db 'germos seed put '
msg_h_q:                db 'hand: ?', 0
msg_h_off:              db 'hand: off', 0
msg_h_busy:             db 'hand: busy', 0
msg_h_seed_none:        db 'seed: none', 0
hw_facts_seed:          db 'facts: seed ', HND_SEED_NAME, 0
hw_place:               db ' place ', 0
hw_file:                db 'file', 0
hw_no_hand:             db ' place none try no sha -', 0
hw_try_no:              db ' try no', 0
hw_try_yes:             db ' try yes', 0
hw_sha:                 db ' sha ', 0
hw_no_record:           db ' seq - good - state -', 0
hw_screen:              db ' screen ', 0
hw_focus_prompt:        db ' focus prompt', 0
hw_focus_app:           db ' focus app', 0
hw_app:                 db ' app ', 0
hw_hands_on:            db ' hands on', 0
hw_hands_off:           db ' hands off', 0
hw_line_none:           db ' line none', 0
hw_line_owner:          db ' line owner', 0
hw_line_hands:          db ' line hands', 0
hw_last:                db ' last ', 0
hw_keys:                db 'hand: keys ', 0
hw_why_all:             db 'all', 0
hw_why_owner:           db 'owner', 0
hw_why_full:            db 'full', 0
hw_why_refused:         db 'refused', 0
msg_h_line:             db 'hand: line', 0
msg_not_by_hands:       db "not by Claude's hands", 0
msg_hands_reserved:     db 'hands: is reserved', 0
note_hands_typed:       db 'hands: typed '
hw_human_no:            db ' human no', 0
hw_human_yes:           db ' human yes', 0
hw_health_none:         db ' health none', 0
hw_health_no:           db ' health no', 0
hw_health_yes:          db ' health yes', 0
hw_last_none:           db ' last --', 0
hw_look_screen:         db 'look: screen ', 0
hw_cursor:              db ' cursor ', 0
hw_pointer:             db ' pointer ', 0
hw_look_row:            db 'look: row ', 0
hw_look_end:            db 'look: end ', 0
hand_guid:              dd 0xA0E320C5   ; a0e320c5-7fa1-4be7-924e-eb16e80d738d
                        dw 0x7FA1, 0x4BE7
                        db 0x92, 0x4E, 0xEB, 0x16, 0xE8, 0x0D, 0x73, 0x8D
note_hands_off:         db 'hands: off'
note_hands_on:          db 'hands: on'
bang_hands_off:         db 'hands off'
bang_hands_on:          db 'hands on'
msg_hands_off:          db 'hands off: Claude can neither type nor look', 0
msg_hands_on:           db 'hands on: Claude may type and look', 0

; ------------------------------------------------------ the words -------

; body_ours - RSI = a "!" body, ECX = its length (bang_line). ZF set and
; EAX = 1 for a molt word ("molt", or "molt " and more), EAX = 2 for a
; part- word (alone, or after "undo install "), with RDX/R8D the word;
; else EAX = 0 (ZF clear unless...). Preserves RSI, RCX.
body_ours:
        cmp     ecx, 4
        jb      .part
        cmp     dword [rsi], 'molt'
        jne     .part
        cmp     ecx, 4
        je      .molt
        cmp     byte [rsi + 4], ' '
        jne     .part
.molt:  mov     eax, 1
        ret
.part:
        mov     rdx, rsi
        mov     r8d, ecx
        cmp     ecx, 13
        jb      .p5
        push    rsi
        push    rcx
        push    rdi
        lea     rdi, [msg_undo_word]
        mov     ecx, 13
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        jne     .p5
        lea     rdx, [rsi + 13]
        lea     r8d, [rcx - 13]
.p5:    cmp     r8d, 5
        jb      .no
        cmp     dword [rdx], 'part'
        jne     .no
        cmp     byte [rdx + 4], '-'
        jne     .no
        xor     eax, eax                ; the word: up to a space or the end
.w:     cmp     eax, r8d
        jae     .wend
        cmp     byte [rdx + rax], ' '
        je      .wend
        inc     eax
        jmp     .w
.wend:  mov     r8d, eax
        mov     eax, 2
        ret
.no:    xor     eax, eax
        ret

; part_refused - RDX/R8D = the word: "<name> is a part", an error, the prompt.
part_refused:
        call    app_close_if_running
        lea     rdi, [l_buf]
        mov     rsi, rdx
        mov     ecx, r8d
        cmp     ecx, 100
        jbe     .c
        mov     ecx, 100
.c:     rep     movsb
        lea     rsi, [w_is_a_part]
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        jmp     molt_refuse

; molt_refuse - RSI = the refusal: on the console, one error, the prompt.
molt_refuse:
        call    console_puts
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line

; molt_says - note_text is a note: journaled, the same on the console.
molt_says:
        lea     rsi, [note_text]
        call    molt_note
        call    console_puts
        jmp     finish_line

; molt_word - RSI = the body ("molt" ...), ECX = its length (PARTS.md,
; "The four words"): a running app closed; on a boot that loaded a part
; the count note first; then the notes scanned and the word acted on.
molt_word:
        cmp     dword [hand_typing], 0  ; ring 9b: the hands' take is refused here,
        je      .owners                 ; before a running app is closed and before
        cmp     ecx, 10                 ; a count note is journaled: a body that
        jb      .owners                 ; begins with the 10 bytes "molt take "
        cmp     dword [rsi], 'molt'     ; (HANDS.md 6.3; every take begins so)
        jne     .owners
        cmp     dword [rsi + 4], ' tak'
        jne     .owners
        cmp     word [rsi + 8], 'e '
        je      hand_refuse
.owners:
        push    rsi
        push    rcx
        call    app_close_if_running
        cmp     dword [part_loaded], 0
        je      .scan
        call    count_point
.scan:
        call    molt_scan
        pop     rcx
        pop     rsi
        cmp     ecx, 4
        je      molt_table
        add     rsi, 5
        sub     ecx, 5
        cmp     ecx, 5
        jbe     .not_take
        cmp     dword [rsi], 'take'
        jne     .not_take
        cmp     byte [rsi + 4], ' '
        jne     .not_take
        add     rsi, 5
        sub     ecx, 5
        call    slot_named
        cmp     eax, -1
        je      .unknown
        jmp     molt_take
.not_take:
        cmp     ecx, 4
        jne     .not_undo
        cmp     dword [rsi], 'undo'
        je      molt_undo
.not_undo:
        call    slot_named
        cmp     eax, -1
        je      .unknown
        jmp     molt_fetch
.unknown:
        lea     rsi, [msg_unknown_slot]
        jmp     molt_refuse

; slot_named - RSI/ECX = a word: EAX = its slot index in this ring's
; table, or -1. Preserves RSI, RCX.
slot_named:
        cmp     ecx, 8
        ja      .none
        test    ecx, ecx
        jz      .none
        push    rdi
        push    rbx
        xor     ebx, ebx
.s:     cmp     ebx, SLOT_N
        jae     .miss
        lea     rdi, [slot_words]
        mov     eax, ebx
        shl     eax, 3
        add     rdi, rax
        push    rsi
        push    rcx
        push    rdi
        repe    cmpsb
        pop     rdi
        pop     rcx
        pop     rsi
        jne     .next
        cmp     ecx, 8
        je      .hit
        cmp     byte [rdi + rcx], 0
        je      .hit
.next:  inc     ebx
        jmp     .s
.hit:   mov     eax, ebx
        pop     rbx
        pop     rdi
        ret
.miss:  pop     rbx
        pop     rdi
.none:  mov     eax, -1
        ret

; molt_table - "! molt": the app panel cleared and the table drawn from
; row 0 (PARTS.md, "The table"); nothing to the conversation.
molt_table:
        call    app_clear
        xor     r12d, r12d              ; the slot
        xor     r13d, r13d              ; the row
.slot:
        cmp     r12d, SLOT_N
        jae     .done
        cmp     r12d, SLOT_DISK         ; ring 8d: the disk's rows only once a disk note exists
        jne     .drawn
        cmp     dword [ms_has_disk], 0
        je      .next
.drawn:
        mov     eax, r12d
        call    slot_rec
        mov     r14, rbx
        lea     rdi, [l_buf]
        mov     eax, r12d
        call    put_slot
        mov     al, ' '
        stosb
        mov     rbx, r14
        call    put_state
        mov     byte [rdi], 0
        call    .row
        movzx   eax, byte [r14 + SS_KIND]
        cmp     eax, ST_SHADOW
        je      .counts
        cmp     eax, ST_LIVE
        jne     .next
.counts:
        mov     rbx, r14
        call    slot_counts
        mov     r15d, eax               ; probation
        call    thr_of                  ; ms_before+0..11 = B, K, M
        lea     rdi, [l_buf]
        lea     rsi, [w_boots_sp]
        call    str_copy
        mov     eax, [ms_vals]
        mov     edx, [thr_tmp]
        call    put_frac
        call    count_word1             ; ring 8d: " keys " or " sweeps "
        call    str_copy
        mov     eax, [ms_vals + 4]
        mov     edx, [thr_tmp + 4]
        call    put_frac
        call    count_word2             ; " mouse " or " reads "
        call    str_copy
        mov     eax, [ms_vals + 8]
        mov     edx, [thr_tmp + 8]
        call    put_frac
        mov     byte [rdi], 0
        call    .row
        lea     rdi, [l_buf]
        lea     rsi, [w_disagreements_sp]
        call    str_copy
        mov     eax, [ms_vals + 12]
        call    put_dec
        lea     rsi, [w_sp_probation_sp]
        call    str_copy
        mov     eax, r15d
        mov     edx, PROBATION
        call    put_frac
        mov     byte [rdi], 0
        call    .row
.next:
        inc     r12d
        jmp     .slot
.done:
        jmp     finish_line
.row:
        mov     ebx, r13d
        lea     rsi, [l_buf]
        call    panel_line
        inc     r13d
        ret

; count_word1, count_word2 - R12D = a slot: RSI = its count words, " keys "
; and " mouse " for i8042, " sweeps " and " reads " for the disk (ring 8d).
count_word1:
        lea     rsi, [w_sp_keys_sp]
        cmp     r12d, SLOT_DISK
        jne     .out
        lea     rsi, [w_sp_sweeps_sp]
.out:   ret
count_word2:
        lea     rsi, [w_sp_mouse_sp]
        cmp     r12d, SLOT_DISK
        jne     .out
        lea     rsi, [w_sp_reads_sp]
.out:   ret

; put_frac - EAX/EDX: "a/b" at RDI. Clobbers RAX, RCX, RDX, R8.
put_frac:
        push    rdx
        call    put_dec
        mov     al, '/'
        stosb
        pop     rax
        call    put_dec
        ret

; thr_of - R14 = a slot's record: thr_tmp = its current build's threshold,
; or zeros.
thr_of:
        xor     eax, eax
        mov     [thr_tmp], eax
        mov     [thr_tmp + 4], eax
        mov     [thr_tmp + 8], eax
        mov     rbx, r14
        lea     rsi, [rbx + SS_BUILD]
        call    ms_bld_lookup
        test    rdi, rdi
        jz      .out
        mov     eax, [rdi + BD_THR]
        mov     [thr_tmp], eax
        mov     eax, [rdi + BD_THR + 4]
        mov     [thr_tmp + 4], eax
        mov     eax, [rdi + BD_THR + 8]
        mov     [thr_tmp + 8], eax
.out:   ret

; other_on_probation - R12D = a slot: ZF clear when a part of another slot
; is on probation.
other_on_probation:
        xor     ecx, ecx
.s:     cmp     ecx, SLOT_N
        jae     .no
        cmp     ecx, r12d
        je      .next
        push    rcx
        mov     eax, ecx
        call    slot_on_probation
        pop     rcx
        jnz     .yes
.next:  inc     ecx
        jmp     .s
.no:    xor     eax, eax
        test    eax, eax
        ret
.yes:   mov     eax, 1
        test    eax, eax
        ret

; molt_take - EAX = the slot (PARTS.md, "The take").
molt_take:
        mov     r12d, eax
        call    slot_rec
        mov     r14, rbx
        lea     rsi, [msg_already_live]
        cmp     byte [rbx + SS_KIND], ST_LIVE
        je      molt_refuse
        lea     rsi, [msg_no_part_take]
        cmp     byte [rbx + SS_KIND], ST_SHADOW
        jne     molt_refuse
        call    other_on_probation
        lea     rsi, [msg_another_probation]
        jnz     molt_refuse
        mov     rbx, r14
        call    slot_counts
        cmp     dword [ms_vals + 12], 0
        je      .threshold
        lea     rdi, [l_buf]
        lea     rsi, [w_disagreements_sp]
        call    str_copy
        mov     eax, [ms_vals + 12]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        jmp     molt_refuse
.threshold:
        call    thr_of
        mov     eax, [ms_vals]
        cmp     eax, [thr_tmp]
        jb      .below
        mov     eax, [ms_vals + 4]
        cmp     eax, [thr_tmp + 4]
        jb      .below
        mov     eax, [ms_vals + 8]
        cmp     eax, [thr_tmp + 8]
        jb      .below
        lea     rdi, [note_text]        ; "molt <slot> live <b>"
        lea     rsi, [w_molt_sp]
        call    str_copy
        mov     eax, r12d
        call    put_slot
        lea     rsi, [w_sp_live_sp]
        call    str_copy
        lea     rsi, [r14 + SS_BUILD]
        mov     ecx, 16
        rep     movsb
        mov     byte [rdi], 0
        jmp     molt_says
.below:
        lea     rdi, [l_buf]
        lea     rsi, [w_below_sp]
        call    str_copy
        mov     eax, [ms_vals]
        mov     edx, [thr_tmp]
        call    put_frac
        call    count_word1             ; ring 8d: the slot's count words
        call    str_copy
        mov     eax, [ms_vals + 4]
        mov     edx, [thr_tmp + 4]
        call    put_frac
        call    count_word2
        call    str_copy
        mov     eax, [ms_vals + 8]
        mov     edx, [thr_tmp + 8]
        call    put_frac
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        jmp     molt_refuse

; molt_undo - "! molt undo" (PARTS.md, "The states and the undo"): the
; slot whose state changed last, one state back.
molt_undo:
        mov     r12d, [ms_last]
        lea     rsi, [msg_nothing_undo]
        cmp     r12d, 0
        jl      molt_refuse
        mov     eax, r12d
        call    slot_rec
        mov     r14, rbx
        lea     rdi, [ms_before]        ; the landing state, built here
        movzx   eax, byte [rbx + SS_KIND]
        cmp     eax, ST_GENERIC
        je      molt_refuse
        mov     byte [ms_before], ST_SHADOW
        mov     byte [ms_before + 1], 0
        xor     r15d, r15d              ; swap
        cmp     eax, ST_SHADOW
        jne     .same_build             ; live or demoted: shadow of the same build
        ; shadow: the state before this build's last install, if its build is
        ; the home entry's previous build; else generic
        lea     rsi, [rbx + SS_BUILD]
        call    ms_bld_lookup
        test    rdi, rdi
        jz      .generic
        cmp     byte [rdi + BD_BKIND], ST_GENERIC
        je      .generic
        push    rdi
        mov     eax, r12d
        call    previous16              ; hex_buf, CF when none
        pop     rdi
        jc      .generic
        lea     rsi, [rdi + BD_BBUILD]
        push    rdi
        lea     rdi, [hex_buf]
        mov     ecx, 16
        repe    cmpsb
        pop     rdi
        jne     .generic
        mov     al, [rdi + BD_BKIND]
        mov     [ms_before], al
        mov     al, [rdi + BD_BWHY]
        mov     [ms_before + 1], al
        lea     rsi, [rdi + BD_BBUILD]
        lea     rdi, [ms_before + 8]
        mov     ecx, 16
        rep     movsb
        mov     r15d, 1
        jmp     .land
.generic:
        mov     byte [ms_before], ST_GENERIC
        jmp     .land
.same_build:
        lea     rsi, [rbx + SS_BUILD]
        lea     rdi, [ms_before + 8]
        mov     ecx, 16
        rep     movsb
.land:
        test    r15d, r15d
        jz      .note
        mov     eax, r12d
        call    home_swap_part
.note:
        lea     rdi, [note_text]
        lea     rsi, [w_molt_sp]
        call    str_copy
        mov     eax, r12d
        call    put_slot
        lea     rsi, [w_sp_undo_sp]
        call    str_copy
        lea     rbx, [ms_before]
        call    put_state
        mov     byte [rdi], 0
        jmp     molt_says

; previous16 - EAX = a slot: hex_buf = the first 16 hex of part-<slot>'s
; previous build; CF when there is no entry or no previous build.
previous16:
        call    part_name
        lea     r14, [name_buf]
        call    home_find_entry
        cmp     eax, -1
        je      .none
        push    r15
        mov     r15d, eax
        call    home_entry_addr
        pop     r15
        cmp     dword [rdi + HE_PREV + HB_SIZE], 0
        je      .none
        lea     rsi, [rdi + HE_PREV + HB_SHA]
        lea     rdi, [hex_buf]
        mov     ecx, 8
        call    put_hex_bytes
        clc
        ret
.none:  stc
        ret

; home_swap_part - EAX = a slot: part-<slot>'s two builds swapped, its
; table sector written (HOME.md's undo).
home_swap_part:
        call    part_name
        lea     r14, [name_buf]
        call    home_find_entry
        cmp     eax, -1
        je      .out
        push    r15
        mov     r15d, eax
        call    home_entry_addr
        push    rdi
        lea     rsi, [rdi + HE_CUR]
        lea     rdi, [undo_build]
        mov     ecx, HB_BYTES / 8
        rep     movsq
        pop     rdi
        push    rdi
        lea     rsi, [rdi + HE_PREV]
        add     rdi, HE_CUR
        mov     ecx, HB_BYTES / 8
        rep     movsq
        pop     rdi
        lea     rsi, [undo_build]
        add     rdi, HE_PREV
        mov     ecx, HB_BYTES / 8
        rep     movsq
        call    home_write_entry_sector
        call    home_recount
        pop     r15
.out:   ret

; molt_fetch - EAX = the slot: "! molt <slot>" (PARTS.md, "The request and
; the part frame"): the request with the machine's identity, the frame's
; checks in order, the part stored under part-<slot>, the install note.
molt_fetch:
        mov     r12d, eax
        call    other_on_probation
        lea     rsi, [msg_another_probation]
        jnz     molt_refuse
        ; the body: "molt <slot> cpu <8 hex> pci <vvvv>:<dddd>:<rr>"
        lea     rdi, [grow_buf]
        mov     byte [rdi], 0x01
        inc     rdi
        lea     rsi, [w_molt_sp]
        call    str_copy
        mov     eax, r12d
        call    put_slot
        lea     rsi, [w_sp_cpu_sp]
        call    str_copy
        push    rdi
        mov     eax, 1
        cpuid
        pop     rdi
        mov     ecx, 8
        call    put_hex_n
        lea     rsi, [w_sp_pci_sp]
        call    str_copy
        push    rbx
        mov     ebx, LPC_BDF
        cmp     r12d, SLOT_DISK         ; ring 8d: the AHCI function disk_select used
        jne     .bdf
        mov     ebx, [ahci_bdf]
.bdf:
        xor     ecx, ecx
        call    pci_cfg_read32
        mov     r13d, eax
        mov     ecx, 8
        call    pci_cfg_read32
        mov     r14d, eax
        pop     rbx
        movzx   eax, r13w
        mov     ecx, 4
        call    put_hex_n
        mov     al, ':'
        stosb
        mov     eax, r13d
        shr     eax, 16
        mov     ecx, 4
        call    put_hex_n
        mov     al, ':'
        stosb
        movzx   eax, r14b
        mov     ecx, 2
        call    put_hex_n
        lea     rsi, [grow_buf]
        mov     rcx, rdi
        sub     rcx, rsi                ; the marker and the body
        inc     qword [obs_page + OBS_REQUESTS]
        mov     qword [obs_page + OBS_MODE], MODE_GROWING
        lea     rax, [comp_region + COMP_RX_OFF]
        mov     [rx_dst], rax
        mov     dword [rx_max], COMP_RX_MAX
        mov     dword [rx_deadline], GROW_TICKS
        push    rcx
        push    rsi
        call    spinner_start
        pop     rsi
        pop     rcx
        call    umbilical_ask
        push    rax
        call    spinner_stop
        pop     rax
        test    eax, eax
        jnz     .answered
        lea     rsi, [msg_no_answer]
        jmp     molt_refuse
.answered:
        lea     rsi, [comp_region + COMP_RX_OFF]
        mov     ecx, [rsi]              ; N
        add     rsi, 4                  ; the kind byte
        test    ecx, ecx
        jz      .not_frame
        cmp     byte [rsi], 0
        jne     .not_refusal
        inc     rsi
        dec     ecx
        call    draw_answer
        inc     qword [obs_page + OBS_ERRORS]
        jmp     finish_line
.not_refusal:
        cmp     byte [rsi], PF_KIND
        jne     .not_frame
        cmp     ecx, PF_HDR
        jb      .not_frame
        cmp     byte [rsi + PFH_ABI], PART_ABI
        jne     .not_frame
        cmp     byte [rsi + PFH_SOURCE], 1
        ja      .not_frame
        cmp     byte [rsi + 3], 0
        jne     .not_frame
        mov     edx, 20
.zero:  cmp     byte [rsi + rdx], 0
        jne     .not_frame
        inc     edx
        cmp     edx, PF_HDR
        jb      .zero
        mov     r13d, [rsi + PFH_LEN]   ; L
        lea     eax, [r13 + PF_HDR]
        cmp     eax, ecx
        jne     .not_frame
        lea     rdx, [msg_too_large]
        cmp     r13d, PART_MAX
        ja      .refused
        lea     rdx, [msg_below_floor]
        cmp     dword [rsi + PFH_BOOTS], 1
        jb      .refused
        lea     rsi, [comp_region + PF_PART_OFF]
        mov     ecx, r13d
        mov     edx, r12d
        call    check_part
        jnc     .store
        lea     rdx, [w_bad_header]
        cmp     eax, 1
        je      .refused
        lea     rdx, [w_bad_hash]
        cmp     eax, 2
        je      .refused
        lea     rdx, [msg_wrong_slot]
        jmp     .refused
.not_frame:
        lea     rdx, [msg_not_frame]
.refused:
        lea     rdi, [l_buf]
        lea     rsi, [msg_part_refused]
        call    str_copy
        mov     rsi, rdx
        call    str_copy
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        jmp     molt_refuse
.store:
        call    home_install_part       ; CF: not kept (said)
        jc      finish_line
        ; the install note, with the frame's threshold
        lea     rdi, [note_text]
        lea     rsi, [w_molt_sp]
        call    str_copy
        mov     eax, r12d
        call    put_slot
        lea     rsi, [w_sp_shadow_sp]
        call    str_copy
        push    rdi
        lea     rsi, [sha_digest]
        mov     ecx, 8
        call    put_hex_bytes
        pop     rsi
        push    rsi
        lea     rdi, [hex_buf]          ; the sha16, for the console line
        mov     ecx, 16
        rep     movsb
        pop     rdi
        add     rdi, 16
        lea     rsi, [comp_region + COMP_RX_OFF + 4]
        mov     r13, rsi
        mov     al, ' '
        stosb
        mov     eax, [r13 + PFH_BOOTS]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [r13 + PFH_KEYS]
        call    put_dec
        mov     al, ' '
        stosb
        mov     eax, [r13 + PFH_PACKETS]
        call    put_dec
        mov     byte [rdi], 0
        lea     rsi, [note_text]
        call    molt_note
        lea     rdi, [l_buf]            ; "part <slot> shadow <sha16>"
        lea     rsi, [w_part_sp]
        call    str_copy
        mov     eax, r12d
        call    put_slot
        lea     rsi, [w_sp_shadow_sp]
        call    str_copy
        lea     rsi, [hex_buf]
        mov     ecx, 16
        rep     movsb
        mov     byte [rdi], 0
        lea     rsi, [l_buf]
        call    console_puts
        jmp     finish_line

; home_install_part - R12D = the slot, R13D = L; the part at comp_region +
; 64: stored under part-<slot> by HOME.md's install unchanged (the blob's
; sectors first, the table sector last, a present entry's build becoming
; its previous; the four choice slots zero); sha_digest its build. CF set
; when not kept, the console told and an error counted.
home_install_part:
        mov     eax, r12d
        call    part_name
        lea     r14, [name_buf]
        cmp     dword [home_present], 0
        je      .full
        lea     rdi, [comp_region + PF_PART_OFF]    ; the tail zeroed to the boundary
        add     rdi, r13
        mov     ecx, r13d
        neg     ecx
        and     ecx, 511
        xor     eax, eax
        rep     stosb
        mov     r15d, r13d
        add     r15d, 511
        shr     r15d, 9                 ; the sectors
        mov     eax, [home_next]
        add     eax, r15d
        jc      .full
        cmp     eax, [part_home + PART_SECTORS]
        ja      .full
        push    r15
        call    home_find_entry
        pop     r15
        cmp     eax, -1
        jne     .replace
        push    r15
        call    home_free_slot
        pop     r15
        cmp     eax, -1
        je      .full
        push    r15
        mov     r15d, eax
        mov     [hip_entry], eax
        call    home_entry_addr
        pop     r15
        push    rdi
        mov     ecx, HOME_ENTRY / 8
        xor     eax, eax
        rep     stosq
        pop     rdi
        lea     rsi, [name_buf]
        mov     ecx, APP_NAME_MAX
        rep     movsb
        jmp     .write
.replace:
        mov     [hip_entry], eax
        push    r15
        mov     r15d, eax
        call    home_entry_addr
        pop     r15
        lea     rsi, [rdi + HE_CUR]
        add     rdi, HE_PREV
        mov     ecx, HB_BYTES / 8
        rep     movsq
.write:
        mov     ebx, [home_next]
        lea     rdi, [comp_region + PF_PART_OFF]
        mov     ecx, r15d
.sector:
        mov     eax, VBLK_T_OUT
        call    home_rw
        add     rdi, 512
        inc     ebx
        dec     ecx
        jnz     .sector
        lea     rsi, [comp_region + PF_PART_OFF]
        mov     ecx, r13d
        lea     rdi, [sha_digest]
        call    sha256
        push    r15
        mov     r15d, [hip_entry]
        call    home_entry_addr
        pop     r15
        mov     [rdi + HE_CUR + HB_SIZE], r13d
        mov     eax, [home_next]
        mov     [rdi + HE_CUR + HB_FIRST], eax
        mov     [rdi + HE_CUR + HB_SECTORS], r15d
        mov     dword [rdi + HE_CUR + HB_ZERO], 0
        push    rdi
        lea     rsi, [sha_digest]
        add     rdi, HE_CUR + HB_SHA
        mov     ecx, 4
        rep     movsq
        pop     rdi
        push    r15
        mov     r15d, [hip_entry]
        call    home_write_entry_sector
        call    home_recount
        pop     r15
        clc
        ret
.full:
        lea     rsi, [msg_home_full]
        lea     rdx, [name_buf]
        lea     rcx, [msg_not_kept]
        call    home_say
        inc     qword [obs_page + OBS_ERRORS]
        stc
        ret

; line_is_molt - EAX = 1 if the line buffer begins "molt " (PARTS.md's
; supersession of NOTEBOOK.md). Preserves everything else.
line_is_molt:
        xor     eax, eax
        cmp     dword [line_len], 5
        jb      .no
        cmp     dword [line_buf], 'molt'
        jne     .no
        cmp     byte [line_buf + 4], ' '
        jne     .no
        mov     eax, 1
.no:    ret

; is_part_entry - RSI = a home entry: ZF set when its name begins "part-".
is_part_entry:
        cmp     dword [rsi], 'part'
        jne     .out
        cmp     byte [rsi + 4], '-'
.out:   ret

; ---------------------------------------------------------------------------
; The AP trampoline.
;
; Copied to a 4 KB-aligned page below 1 MB, because a processor coming out of
; INIT-SIPI-SIPI starts in real mode at CS = vector<<8, IP = 0. It therefore
; cannot contain a single absolute address of its own: it derives its base from
; CS, and every value it cannot compute is patched in by the BSP beforehand.
;
; Real mode -> 32-bit protected mode -> long mode, the conventional route. The
; one-shot trick of setting PE and PG together is deliberately NOT used: it
; runs briefly with a real-mode CS cache in long mode, which is not
; architecturally defined, and this code has to survive Stage 7 on real metal.
; ---------------------------------------------------------------------------
tramp_start:
bits 16
        cli
        cld
        mov     ax, cs
        mov     ds, ax
        movzx   ebx, ax
        shl     ebx, 4                  ; EBX = this page's physical address

        o32 lgdt [TR_GDTR32]            ; DS is CS, so this is page-relative
        mov     eax, cr0
        or      eax, 1                  ; PE
        mov     cr0, eax
        jmp     far dword [TR_FPTR_PM32]

bits 32
tramp_pm32:
        mov     ax, 0x10
        mov     ds, ax
        mov     es, ax
        mov     ss, ax
        mov     fs, ax
        mov     gs, ax

        mov     eax, cr4
        or      eax, 1 << 5             ; PAE
        mov     cr4, eax

        mov     eax, [ebx + TR_CR3]
        mov     cr3, eax                ; the BSP's tables, already built

        mov     ecx, 0xC0000080         ; EFER
        rdmsr
        or      eax, 1 << 8             ; LME
        wrmsr

        mov     eax, cr0
        or      eax, 0x80010001         ; PG | WP | PE (ring 8a: .text read-only)
        mov     cr0, eax
        jmp     far dword [ebx + TR_FPTR_LONG]

        ; Everything above must fit below the patch area.
        times   TR_GDTR32-($-tramp_start) db 0
        times   TR_PAGE_USED-($-tramp_start) db 0
tramp_end:
bits 64

        align   SECT_ALIGN, db 0
text_end:
text_size       equ     text_end - text_start

; ===========================================================================
; .data - initialised
; ===========================================================================
data_start:

image_handle:   dq      0               ; EFI_HANDLE we were loaded as
system_table:   dq      0               ; EFI_SYSTEM_TABLE *
boot_services:  dq      0               ; EFI_BOOT_SERVICES *

; The eleven lines of the spec (items 10 and 12 add disk and notebook), then
; the raw echo of what is typed, and nothing else on this channel.

msg_edid:       db      'S7: edid ', 0
msg_edid_none:  db      'S7: edid none', 13, 10, 0
msg_gpt_written: db     'S7: gpt written', 13, 10, 0
; DISK.md's GUIDs as stored: the first three fields little-endian.
guid_disk:      db      0x05,0xa5,0x74,0x2b,0x46,0xe2,0x9d,0x46,0x8d,0x73,0x3b,0xfd,0xc5,0x2a,0x8d,0xf0
; DISK.md's entries 0 and 1, byte for byte from the document's own Python:
; the notes partition at 2048-34815, the home at 34816-67583.
gpt_entry_image:
                db      0x57,0x55,0x84,0x50,0x34,0xee,0x31,0x47,0x8b,0x83,0xd1,0xd6,0xf1,0x4f,0xd8,0xc5
                db      0x7e,0x29,0x5d,0x6e,0xcb,0x0e,0xc5,0x48,0x92,0xc8,0x4a,0x93,0xf4,0xe9,0x8d,0x44
                db      0x00,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0xff,0x87,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x47,0x00,0x65,0x00,0x72,0x00,0x6d,0x00
                db      0x4f,0x00,0x53,0x00,0x20,0x00,0x6e,0x00,0x6f,0x00,0x74,0x00,0x65,0x00,0x73,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x07,0x40,0x6d,0x45,0x03,0xd8,0xa0,0x41,0xa6,0x61,0xca,0x73,0x6d,0xdc,0xf9,0x6b
                db      0x69,0x91,0xbc,0x82,0x31,0xce,0xd9,0x4f,0xbf,0x05,0x63,0xc7,0x52,0x17,0x26,0xeb
                db      0x00,0x88,0x00,0x00,0x00,0x00,0x00,0x00,0xff,0x07,0x01,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x47,0x00,0x65,0x00,0x72,0x00,0x6d,0x00
                db      0x4f,0x00,0x53,0x00,0x20,0x00,0x68,0x00,0x6f,0x00,0x6d,0x00,0x65,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
                db      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
msg_install_word: db    'install'                       ; 7 bytes, compared
msg_undo_word:  db      'undo install '                 ; 13 bytes, compared
msg_installed:  db      'installed ', 0                 ; HOME.md's console lines
msg_home_full:  db      'home image full: ', 0
msg_no_home:    db      'no home image: ', 0
msg_not_kept:   db      ' not kept', 0
msg_restored:   db      ': previous build restored', 0
msg_no_previous: db     ' has no previous build', 0
msg_no_app:     db      'no app named ', 0
msg_bad_hash:   db      ': build does not match its hash', 0
msg_empty:      db      0
msg_nic:        db      'S7: nic ', 0
msg_link:       db      'S7: link up', 13, 10, 0
                align   2
e1k_ids:        dw      0x10D3, 0x1502, 0x1503  ; 82574L, 82579LM, 82579V (WIRE.md)
msg_choices_prompt: db  '? ask   ! grow'
msg_choices_prompt_len equ $ - msg_choices_prompt
msg_choices_prompt_app: db '? ask   ! grow   Tab app   Esc exit'
msg_choices_prompt_app_len equ $ - msg_choices_prompt_app
msg_choices_app_tail: db 'Esc exit   Tab prompt'
msg_choices_app_tail_len equ $ - msg_choices_app_tail
; Ring 7d (stage7/TRIALS.md): the reserved word and prefix, the refusals,
; the notes' words, the console lines, the cue table.
msg_trial_word: db      'trial'                         ; 5 bytes, compared
msg_trial_prefix: db    'trial '                        ; 6 bytes, compared (A1); the strip's word too
msg_no_mouse:   db      'no mouse', 0
msg_app_running: db     'an app is running', 0
msg_one_sitting: db     'one sitting a boot', 0
msg_concluded:  db      'trial concluded', 0
msg_reserved:   db      'trial is reserved', 0
msg_note_trial: db      'trial ', 0
msg_note_sitting: db    'trial sitting ', 0
msg_note_block: db      'trial block ', 0
msg_note_verdict: db    'trial verdict ', 0
msg_done_w:     db      ' done', 0
msg_aborted_w:  db      ' aborted ', 0
msg_miss:       db      'miss', 0
msg_order_odd:  db      'ABBA BAAB', 0
msg_order_even: db      'BAAB ABBA', 0
msg_click:      db      'click: ', 0
msg_block_w:    db      'block ', 0
msg_of8_rest:   db      ' of 8 - rest', 0
msg_sitting_row: db     'sitting ', 0
msg_done_row:   db      'done', 0
msg_aborted_row: db     'aborted ', 0
item_words:     db      'ask', 0, 0, 'grow', 0, 'app', 0, 0, 'exit', 0     ; five bytes each
target_args:    db      '?', '!', 9, 0x1B               ; the item's key, as choices_hit reports it
msg_trial2_word: db     'trial 2'                       ; 7 bytes, compared (ring 8t)
msg_trial2_mode: db     'trial2 '                       ; 7 bytes: the strip's word
msg_note2_trial: db     'trial2 ', 0
msg_note2_sitting: db   'trial2 sitting ', 0
msg_note2_block: db     'trial2 block ', 0
msg_note2_verdict: db   'trial2 verdict ', 0
msg_note2_prefer: db    'trial2 prefer ', 0
msg_concluded2: db      'trial 2 concluded', 0
msg_part_slot:  db      "a part is in the pointer's slot", 0
msg_order2_odd: db      'GBBG BGGB', 0
msg_order2_even: db     'BGGB GBBG', 0
msg_warmup_rest: db     'warm-up done - rest', 0
msg_question:   db      'easier? g, b or n', 0
msg_saved:      db      'saved - power off when you like', 0
msg_hits_w:     db      'hits ', 0
msg_misses_w:   db      ' misses ', 0
msg_verdict_w:  db      'verdict ', 0
msg_prefer_row: db      'prefer ', 0
msg_skip:       db      'skip', 0
layout_letters: db      'ABG'
msg_due:        db      'trial2: due sitting ', 0
msg_concl:      db      'trial2: concluded verdict ', 0
msg_default_w:  db      ' default ', 0
msg_offer_a:    db      'trial 2 sitting ', 0
msg_offer_b:    db      ': press Enter to start', 0
cue_table2:     db      0, 2, 1, 3, 2, 1, 0, 2, 0, 3, 2, 3, 0, 1, 2, 1, 3, 2, 3, 2, 0, 1, 3, 2, 0, 1, 0, 3, 1, 0, 2, 3, 1, 2, 3, 0, 1, 0, 1, 2, 0, 3, 2, 0, 1, 3, 0, 3, 2, 1, 1, 0, 3, 0, 3, 1, 3, 1, 3, 2, 0, 2, 1, 2, 3, 2, 0, 2, 0, 1, 0, 3, 0, 3, 0, 1, 3, 1, 2, 0, 2, 1, 3, 2, 1, 2, 3, 2, 1, 0, 3, 1, 0, 2, 3, 1, 2, 1, 0, 1, 2, 0, 3, 1, 3, 2, 0, 2, 3, 0, 1, 0, 2, 3, 0, 2, 1, 0, 3, 2, 1, 0, 3, 2, 3, 1, 0, 3, 1, 2, 0, 3, 0, 3, 2, 0, 1, 0, 1, 2, 0, 1, 3, 1, 2, 3, 2, 1, 2, 3, 3, 0, 1, 2, 1, 0, 3, 1, 2, 0, 2, 3, 0, 2, 0, 3, 1, 2, 3, 1   ; TRIALS2.md: the warm-up, then blocks 1-8
cue_table:      db      1, 0, 3, 2, 1, 3, 0, 2, 3, 0, 2, 3, 1, 0, 2, 1, 3, 0, 1, 3, 3, 2, 0, 1, 3, 0, 2, 1, 0, 1, 0, 1, 2, 3, 0, 2, 1, 3, 2, 3, 1, 3, 0, 2, 1, 0, 3, 2, 0, 2, 2, 0, 1, 3, 2, 3, 0, 1, 3, 1, 3, 1, 2, 0, 3, 2, 1, 0, 1, 0, 0, 2, 3, 1, 0, 3, 2, 1, 3, 2   ; TRIALS.md's table, block by block
strip_tmpl0:    db      'up 000000 core 00 fr 000000 00.0/00.0 ph 00.0/00.0 k 0000 hw 000 err 000 step 00.0/00.0'
strip_tmpl1:    db      'prompt             q 000 n 000 g 000/000 disk 0000 000000 w 000 000000 io 000000/000000'
mode_words:     db      'prompt     ', 'asking     ', 'growing    ', 'running    ', 'installing '
block_glyph:    db      0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
arrow_glyph:    db      0x01, 0x03, 0x07, 0x0F, 0x1F, 0x0D, 0x19, 0x30   ; GLASS.md, "The cursor"
strip_tmpl_pt:  db      ' pt 00.0/00.0 pk 0000 cl 000'
msg_no_answer:  db      'no answer from the broker', 0
msg_nothing_ask: db     'nothing to ask', 0
msg_nothing_grow: db    'nothing to grow', 0
msg_bad_frame:  db      'bad component frame', 0
spin_chars:     db      '-', '\', '|', '/'
msg_kbd:        db      'S7: keyboard ready', 13, 10, 0
msg_mouse:      db      'S7: mouse ready', 13, 10, 0
msg_i8042_ok:   db      'i8042: self-test ok', 13, 10, 0      ; ring 7c: their own prefix, no S7: count moves
msg_mouse_ok:   db      'i8042: mouse reset ok', 13, 10, 0
msg_mouse_none: db      'i8042: mouse none', 13, 10, 0
err_i8042_self: db      'i8042 self-test failed', 0
err_i8042_cmd:  db      'i8042 command byte not answered', 0
err_i8042_ibf:  db      'i8042 input buffer never emptied', 0


err_ap_high:    db      'ap_entry sits above 4GB - the trampoline cannot reach it', 0
err_shadow:     db      'console shadow too small for this mode - raise SHADOW_SIZE', 0
err_too_small:  db      'mode too small for the glass', 0
err_disk_small: db      'disk too small for the two partitions', 0
err_vio_cap:    db      'virtio device lacks a modern capability (common, notify or device)', 0
err_vio_reset:  db      'virtio device did not complete its reset', 0
err_vio_v1:     db      'virtio device does not offer VIRTIO_F_VERSION_1 - legacy only', 0
err_vio_feat:   db      'virtio device refused our features - FEATURES_OK not set', 0
err_vio_missing: db     'virtio device does not offer a feature this driver needs', 0
err_no_nic:     db      'no network device on PCI bus 0 (e1000e or virtio-net)', 0
err_e1k_bar:    db      'nic BAR0 is not a memory BAR', 0
err_e1k_reset:  db      'nic did not complete its reset', 0
err_e1k_mac:    db      'nic has no address in RAL/RAH', 0
err_e1k_link:   db      'nic link did not come up within 10 s', 0
err_e1k_ring:   db      'nic ring sits above 4GB', 0
err_nic_tx:     db      'nic transmit timed out', 0
; The state line before that error (e1k_tx_state, ring 7c item 17); its
; prefix and its first field apart since item 20, the monitor's d command
; printing the same fields after "mon: ".
msg_e1k_prefix: db      'e1k: ', 0
msg_tdh:        db      'tdh ', 0
msg_e1k_tdt:    db      ' tdt ', 0
msg_e1k_status: db      ' status 0x', 0
msg_e1k_ctrl:   db      ' ctrl 0x', 0
msg_e1k_tctl:   db      ' tctl 0x', 0
msg_e1k_txdctl: db      ' txdctl 0x', 0
msg_e1k_tarc0:  db      ' tarc0 0x', 0
msg_e1k_ctrlext: db     ' ctrlext 0x', 0
msg_e1k_fwsm:   db      ' fwsm 0x', 0
msg_e1k_sta:    db      ' sta 0x', 0
; The device's own ring registers beside what we wrote (item 19).
msg_e1k_tdlen:  db      ' tdlen ', 0
msg_e1k_tdbal:  db      ' tdbal 0x', 0
msg_e1k_tdbah:  db      ' tdbah 0x', 0
msg_e1k_expect: db      ' expect 0x', 0
; A ring register that would not hold its value (e1k_hold_err, item 19).
msg_e1k_hold:   db      'nic register 0x', 0
msg_e1k_wrote:  db      ' wrote 0x', 0
msg_e1k_read:   db      ' read 0x', 0
msg_e1k_hold_tail: db   ' - it will not hold its value', 0
; The serial monitor (e1k_monitor, item 20).
msg_mon:        db      'mon: ', 0
msg_mon_ready:  db      'mon: ready', 0
msg_mon_what:   db      'mon: ?', 0
msg_mon_bye:    db      'mon: bye', 0
msg_mon_r:      db      'mon: r ', 0
msg_mon_w:      db      'mon: w ', 0
msg_mon_read:   db      ' read ', 0
msg_mon_t:      db      'mon: t tdh ', 0
msg_mon_m:      db      'mon: m ', 0
; The d command's registers after the e1k: fields: dw offset, db kind (0
; eight hex digits, 1 decimal), the name; dw 0xFFFF ends the table. The
; names sit inline so no address is stored (a dq label would be an RVA).
mon_d_table:
        dw      E1K_PBA
        db      0, ' pba 0x', 0
        dw      E1K_WUC
        db      0, ' wuc 0x', 0
        dw      E1K_WUFC
        db      0, ' wufc 0x', 0
        dw      E1K_MANC
        db      0, ' manc 0x', 0
        dw      E1K_FCRTL
        db      0, ' fcrtl 0x', 0
        dw      E1K_FCRTH
        db      0, ' fcrth 0x', 0
        dw      E1K_FCTTV
        db      0, ' fcttv 0x', 0
        dw      E1K_KABGTXD
        db      0, ' kabgtxd 0x', 0
        dw      E1K_FEXTNVM3
        db      0, ' fextnvm3 0x', 0
        dw      E1K_EXTCNF_CTRL
        db      0, ' extcnf 0x', 0
        dw      E1K_RDLEN
        db      1, ' rdlen ', 0
        dw      E1K_RDH
        db      1, ' rdh ', 0
        dw      E1K_RDT
        db      1, ' rdt ', 0
        dw      E1K_RXDCTL
        db      0, ' rxdctl 0x', 0
        dw      E1K_GCR
        db      0, ' gcr 0x', 0
        dw      0xFFFF
err_vq_size:    db      'virtqueue size is 0, above VQ_MAX, or not a power of two', 0

; The shared font, byte for byte the file the pixel checker renders from.
; 128 glyphs, 8 bytes each, row per byte, bit 0 leftmost - stage2/FONT.md.
        align   8
font8x8:        incbin  "stage2/font8x8.bin"

; Scancode set 1, US layout, unshifted - the owner's decision 3. Make code in,
; character out: 13 is Enter, 8 is Backspace, 0 is "not a key this stage
; listens to" (Esc, Tab, the modifiers, the function keys, the keypad).
        align   8
scan1_map:
        db      0, 0x1B                                 ; 00 -, 01 Esc (a component's way home)
        db      '1','2','3','4','5','6','7','8','9','0' ; 02-0B
        db      '-','='                                 ; 0C, 0D
        db      8, 9                                    ; 0E Backspace, 0F Tab (focus, ring 6a)
        db      'q','w','e','r','t','y','u','i','o','p' ; 10-19
        db      '[',']'                                 ; 1A, 1B
        db      13, 0                                   ; 1C Enter, 1D LCtrl
        db      'a','s','d','f','g','h','j','k','l'     ; 1E-26
        db      ';', 0x27, '`'                          ; 27 ; 28 ' 29 `
        db      0, '\'                                  ; 2A LShift, 2B
        db      'z','x','c','v','b','n','m'             ; 2C-32
        db      ',','.','/'                             ; 33-35
        db      0, 0                                    ; 36 RShift, 37 kp*
        db      0, ' '                                  ; 38 LAlt, 39 Space
        times   128 - ($ - scan1_map) db 0              ; 3A-7F: nothing

; The shifted US layout: capitals, the symbols over the digits, and '?' over
; '/' - the smallest thing that makes the "? " marker typeable (plan decision
; 10). Same shape as the unshifted table; Caps Lock, Ctrl and Alt stay
; ignored.
scan1_shift_map:
        db      0, 0x1B                                 ; 00 -, 01 Esc
        db      '!','@','#','$','%','^','&','*','(',')' ; 02-0B
        db      '_','+'                                 ; 0C, 0D
        db      8, 9                                    ; 0E Backspace, 0F Tab (focus, ring 6a)
        db      'Q','W','E','R','T','Y','U','I','O','P' ; 10-19
        db      '{','}'                                 ; 1A, 1B
        db      13, 0                                   ; 1C Enter, 1D LCtrl
        db      'A','S','D','F','G','H','J','K','L'     ; 1E-26
        db      ':', '"', '~'                           ; 27 : 28 " 29 ~
        db      0, '|'                                  ; 2A LShift, 2B
        db      'Z','X','C','V','B','N','M'             ; 2C-32
        db      '<','>','?'                             ; 33-35
        db      0, 0                                    ; 36 RShift, 37 kp*
        db      0, ' '                                  ; 38 LAlt, 39 Space
        times   128 - ($ - scan1_shift_map) db 0        ; 3A-7F: nothing

; Our own GDT. Four descriptors, flat, base 0, limit 4 GB.
;
;   0x08  64-bit code   - what the BSP and every woken core runs in
;   0x10  data          - flat, for every data selector
;   0x18  32-bit code   - used only by the AP trampoline's middle step, on the
;                         way from real mode up to long mode
        align   8
gdt:
        dq      0x0000000000000000      ; 0x00 null
        dq      0x00AF9A000000FFFF      ; 0x08 code64: L=1, present, ring 0
        dq      0x00CF92000000FFFF      ; 0x10 data:   writable, 4 GB
        dq      0x00CF9A000000FFFF      ; 0x18 code32: D=1, present, ring 0
gdt_end:

; The 64-bit pseudo-descriptor for lgdt. The base is filled in at runtime,
; because we do not know where we were loaded.
gdtr:           dw      gdt_end - gdt - 1
                dq      0
; And the 32-bit form the trampoline needs, since a processor in real mode
; cannot load a 64-bit base. The GDT is below 4 GB, so this is always enough.
gdtr32:         dw      gdt_end - gdt - 1
                dd      0

; The IDT pseudo-descriptor. Base filled in by setup_idt at runtime; loaded by
; the BSP there and by every AP before it parks.
idtr:           dw      256*16 - 1
                dq      0

; EFI_ACPI_20_TABLE_GUID, 8868e871-e4f1-11d3-bc22-0080c73c8881. The entry in
; the EFI configuration table under this GUID is the ACPI 2.0 RSDP.
        align   8
acpi_guid:      dd      0x8868e871
                dw      0xe4f1
                dw      0x11d3
                db      0xbc, 0x22, 0x00, 0x80, 0xc7, 0x3c, 0x88, 0x81


; The service table (GERMLINE.md): ABI version, size, four addresses filled
; at boot. A component finds it in RDI.
        align   8
svc_table:      dd      APP_ABI         ; ABI version, 2
                dd      40              ; the table's size in bytes
                dq      0               ; draw_text
                dq      0               ; panel_size
                dq      0               ; ticks_ms
                dq      0               ; fill

        align   8
gop_ptr:        dq      0               ; EFI_GRAPHICS_OUTPUT_PROTOCOL *
info_ptr:       dq      0               ; the mode info QueryMode allocates
info_size:      dq      0
fb_base:        dq      0               ; framebuffer physical address
fb_size:        dq      0               ; framebuffer length in bytes
fb_width:       dd      0               ; HorizontalResolution
fb_height:      dd      0               ; VerticalResolution
fb_pps:         dd      0               ; PixelsPerScanLine - the stride, in pixels
fb_format:      dd      0               ; 0 = RGB reserved, 1 = BGR reserved
best_area:      dd      0
best_w:         dd      0

; The molt's words and refusals, the seed's (PARTS.md, "The four words");
; the strings the loader reads are inside its .text.
w_sp_disagree_sp: db    ' disagree ', 0
w_sp_count_sp:  db      ' count ', 0
w_is_a_part:    db      ' is a part', 0
msg_unknown_slot: db    'unknown slot', 0
msg_already_live: db    'already live', 0
msg_no_part_take: db    'no part to take', 0
msg_another_probation: db 'another part is on probation', 0
msg_nothing_undo: db    'nothing to undo', 0
w_disagreements_sp: db  'disagreements ', 0
w_below_sp:     db      'below threshold: boots ', 0
w_boots_sp:     db      'boots ', 0
w_sp_keys_sp:   db      ' keys ', 0
w_sp_mouse_sp:  db      ' mouse ', 0
w_sp_probation_sp: db   ' probation ', 0
w_sp_live_sp:   db      ' live ', 0
w_sp_undo_sp:   db      ' undo ', 0
w_sp_cpu_sp:    db      ' cpu ', 0
w_sp_pci_sp:    db      ' pci ', 0
w_sp_shadow_sp: db      ' shadow ', 0
w_part_sp:      db      'part ', 0
msg_too_large:  db      'too large', 0
msg_below_floor: db     'below the floor', 0
msg_wrong_slot: db      'wrong slot', 0
msg_not_frame:  db      'not a part frame', 0
msg_part_refused: db    'part refused: ', 0
msg_molt_reserved: db   'molt is reserved', 0
w_molt_healthy: db      'molt healthy ', 0
w_s8_healthy:   db      'S8: healthy ', 0

        align   FILE_ALIGN, db 0
data_raw_end:
data_raw_size   equ     data_raw_end - data_start

; ===========================================================================
; .data - BSS.
;
; Declared with ABSOLUTE rather than plain resb. In -f bin everything is one
; contiguous progbits blob, so a bare resb is zero-FILLED into the output file;
; absolute reserves the addresses without emitting a byte, which is what we
; want - the loader zero-fills VirtualSize minus SizeOfRawData for us, and the
; artefact stays the size of the code that is actually in it.
; ===========================================================================
absolute data_raw_end
bss_start:
        alignb  16
map_size:       resq    1               ; in: buffer size; out: bytes used
map_key:        resq    1               ; the key ExitBootServices demands
desc_size:      resq    1               ; stride between descriptors, NOT 40
desc_ver:       resq    1
tramp_addr:     resq    1               ; where the AP trampoline landed

        alignb  16
map_buf:        resb    MAP_BUF_SIZE

        alignb  16
bsp_stack:      resb    BSP_STACK_SIZE
bsp_stack_top:

        alignb  64
next_index:     resd    1               ; next free core index, handed out with xadd
checkin:        resd    1               ; cores that have arrived and parked

        alignb  16
log_len:        resd    1               ; bytes of boot log mirrored so far
        alignb  16
log_buf:        resb    LOG_BUF_SIZE    ; the mirror the console will replay

        alignb  16
core_count:     resd    1               ; enabled processors the MADT listed
bsp_apic_id:    resd    1
apic_x2:        resd    1               ; non-zero if the APIC is in x2APIC mode
apic_base_msr:  resq    1
apic_mmio:      resq    1               ; xAPIC register block, normally FEE00000
apic_ids:       resd    MAX_CORES

; One stack per core. Index 0 is the BSP's and it keeps bsp_stack, so these are
; indices 1 upwards; the array is sized for MAX_CORES either way.
        alignb  16
ap_stacks:      resb    MAX_CORES * AP_STACK_SIZE
ap_stacks_top:

; The IDT itself: 256 gates of 16 bytes. Zero-filled BSS means every gate not
; explicitly set is simply not present.
        alignb  16
idt:            resb    256*16

; The screen's cells, and the conversation panel's (GLASS.md, "The
; screen"). The console's shadow is the conversation surface's cells.
        alignb  16
scr_cols:       resd    1               ; the screen's cells across = width / 16
scr_rows:       resd    1               ; cells down = height / 16
app_cols:       resd    1               ; the app panel's
app_rows:       resd    1
con_cols:       resd    1               ; the conversation panel's
con_rows:       resd    1
cur_row:        resd    1
cur_col:        resd    1
con_ready:      resd    1               ; non-zero once the tee may draw
prompt_min:     resd    1               ; the column typed text starts at
bg_pix:         resd    1               ; background, encoded for the mode
fg_pix:         resd    1               ; foreground, encoded for the mode
        alignb  16
shadow:         resb    SHADOW_SIZE     ; one byte per cell - what is on screen

; The other surfaces and every dirty-row array; the glass core's
; handshake, its frame slot, and its line buffer.
        alignb  64
strip_cells:    resb    STRIP_CELLS
choices_cells:  resb    STRIP_CELLS
        alignb  64
app_cells:      resb    PANEL_CELLS
        alignb  64
strip_dirty:    resb    SURF_ROWS_MAX
choices_dirty:  resb    SURF_ROWS_MAX
conv_dirty:     resb    SURF_ROWS_MAX
app_dirty:      resb    SURF_ROWS_MAX
        alignb  64
glass_ready:    resd    1               ; the glass core has checked in
glass_go:       resd    1               ; the boot processor has started it
        alignb  8
frame_ticks:    resq    1               ; TSC ticks per frame slot

; The running app (GLASS.md, "Running an app"): whether one runs, its
; declared choices as the header carried them, the step pacing, and the
; choices row's line buffer.
        alignb  16
app_running:    resd    1
app_has_point:  resd    1               ; the running blob announces point (ring 6c)
        alignb  8
step_begin:     resq    1               ; the TSC when the last step began
step_gap:       resq    1               ; STEP_GAP_MS in ticks
app_choices:    resb    APP_CHOICES * APP_CHOICE_BYTES
choices_line:   resb    128
strip_line:     resb    128             ; the glass core's formatting scratch

; The keyboard ring. The interrupt writes head, the main loop writes tail,
; and neither touches the other's index - single producer, single consumer.
        alignb  64
kbd_head:       resd    1
kbd_tail:       resd    1
kbd_e0:         resd    1               ; an 0xE0 prefix swallows its successor
kbd_shift:      resd    1               ; non-zero while a Shift key is held
spin_phase:     resd    1               ; which of - \ | / is on screen
spin_count:     resd    1               ; breaths since the last spin
        alignb  16
kbd_ring:       resb    KBD_RING_SIZE
        alignb  16
kbd_stamps:     resq    KBD_RING_SIZE   ; the TSC when each scancode arrived
key_stamp:      resq    1               ; the stamp of the key kbd_next last returned

; The mouse ring (ring 6c): the handler writes head, the main loop writes
; tail; the packet machine's phase, bytes and stamp; the buttons held by the
; previous packet; whether the eighteenth line has gone out.
        alignb  64
mse_head:       resd    1
mse_tail:       resd    1
mse_phase:      resd    1               ; 0, 1 or 2: bytes of the packet so far
mse_prev:       resd    1               ; the buttons held after the previous packet
mouse_announced: resd   1
        alignb  8
mse_stamp0:     resq    1               ; the TSC at the packet's first byte
mse_pkt:        resb    4               ; the packet's bytes as they arrive
        alignb  16
mse_ring:       resb    MSE_RING_SIZE * MSE_ENTRY
mse_cur:        resb    MSE_ENTRY       ; the entry mouse_next last popped

; The glass core's cursor state (ring 6c): where the arrow was last drawn,
; whether it has been drawn at all, the pointer's pending snapshot for the
; frame, and the strip line's length for the row being put.
        alignb  16
arrow_cell:     resq    1
arrow_on:       resd    1
strip_line_len: resd    1
ptr_pend_snap:  resq    1

; The choices row's click targets (ring 6c), rebuilt with the row.
        alignb  16
hit_count:      resd    1
hit_table:      resb    HIT_MAX * HIT_ENTRY

; Ring 7d - the trial's state (stage7/TRIALS.md); the page holds what a
; reader needs, this holds the rest.
        alignb  8
trial_active:   resd    1
trial_ended:    resd    1               ; a sitting ended in this boot
trial_state:    resd    1               ; TS_*
trial_cur_ms:   resd    1
trial_med:      resd    1
abort_block:    resd    1
scan_verdict:   resd    1
scan_sittings:  resd    1
scan_done_count: resd   1
cell_inverse:   resd    1               ; draw_cell: the colours swapped for this cell
trial_until:    resq    1               ; the pause's or the rest's end, TSC
trial_order:    resq    1               ; the order string
cue_pend_snap:  resq    1
trial_ms:       resd    T2_CUES         ; the block's hits, ms (ring 8t: twenty)
sort_buf:       resd    T2_CUES
blk_this:       resb    TRIAL_BLOCKS * BLK_ENTRY    ; this sitting's blocks, for the table
cur_blocks:     resb    TRIAL_BLOCKS * BLK_ENTRY    ; journal_scan's current sitting
done_blocks:    resb    3 * TRIAL_BLOCKS * BLK_ENTRY
note_buf:       resb    64
serial_buf:     resb    72
row_buf:        resb    64
last_buf:       resb    32              ; the table's last row (an abort)

; Ring 8t - trial two's state (trials/TRIALS2.md).
        alignb  8
trial_kind:     resd    1               ; 1 trial one, 2 trial two: the sitting's family
row_style:      resd    1               ; row_to_boxes: 0 B's boxes, 1 G's grouped text
t2_hits:        resd    1               ; the sitting's hits and misses over blocks 1-8
t2_misses:      resd    1
t2_sittings:    resd    1               ; the trial-two sitting notes on the notebook
t2_any:         resd    1               ; a trial2 note on the notebook (the boot's)
t2_verdict:     resd    1               ; a trial2 verdict note on the notebook
t2_vnow:        resd    1               ; this sitting's end journaled the verdict
t2_vletter:     resd    1               ; the boot's last trial2 verdict letter
t2_answer:      resd    1
t2_mean:        resq    1               ; the verdict's mean, signed
scan2_sittings: resd    1               ; journal_scan2: the sitting-start notes
scan2_verdict:  resd    1               ; a trial2 verdict note
scan2_done:     resd    1               ; done sittings recorded, at most four
scan2_cur:      resd    1               ; the done slot the last done note filled, -1 none
scan2_slot:     resd    1               ; the i8042 slot's state by its molt notes
scan2_num:      resd    1
scan2_par:      resd    1               ; the current sitting's order: 1 odd, 0 even
done2_num:      resd    4
done2_par:      resd    4
done2_pref:     resb    8               ; 'g', 'b', 'n', 's' (skip), 0 none
cur2_blocks:    resb    TRIAL_BLOCKS * BLK_ENTRY
done2_blocks:   resb    4 * TRIAL_BLOCKS * BLK_ENTRY
t2_line:        resb    80
        alignb  16
flush_buf:      resb    512             ; FLUSH CACHE EXT's buffer: never filled

; The display's EDID (GLASS.md, "The screen").
        alignb  16
edid_w:         resd    1               ; the preferred width, 0 if none stated
edid_h:         resd    1
edid_mode:      resd    1               ; the GOP mode that matches it, or -1
edid_bar:       resd    1
edid_buf:       resb    EDID_BYTES

; The virtio devices. One owner - the BSP - so none of this needs a lock. A
; device block per device (the VIO_* layout at the top of the file): the
; disk's, with its one queue, and the NIC's, with its receive and transmit
; queues.
        alignb  16
spare_next:     resd    1               ; pages handed out of the spare pool
phys_limit:     resq    1               ; 1 << physical address width
        alignb  16
nic_dev:        resb    VIO_BLOCK_SIZE

; The AHCI controller and the chosen port (DISK.md): the BDF and the ABAR,
; the port's registers, the ports identified and their words, the two
; partition descriptors, then the command list (1 KB aligned), the FIS
; receive area (256-aligned), the command table (128-aligned), the IDENTIFY
; data, and the table's sectors as read. One owner - the BSP.
        alignb  16
ahci_bdf:       resd    1
ahci_found:     resd    1
ahci_abar:      resq    1
ahci_port_regs: resq    1
ahci_port:      resd    1               ; the chosen port's index
ahci_pi:        resd    1
ahci_sectors:   resd    1               ; the open port's disk, in 512-byte sectors
ports_mask:     resd    1               ; the ports identified, one bit each
gpt_usable_first: resd  1
gpt_usable_last: resd   1
gpt_ecrc:       resd    1
        alignb  16
port_sectors:   resd    MAX_PORTS
port_word:      resb    MAX_PORTS
        alignb  16
part_notes:     resb    8               ; PART_BASE, PART_SECTORS
part_home:      resb    8
disk_sectors:   resd    1               ; the notes partition's capacity, in sectors
        alignb  1024
ahci_clb:       resb    1024            ; 32 command headers; slot 0 is the one used
        alignb  256
ahci_fb:        resb    256
        alignb  128
ahci_ct:        resb    256             ; the FIS, the ACMD, one PRD
        alignb  512
ahci_ident:     resb    512
gpt_sec0:       resb    512             ; sector 0 and sector 1 of a disk, contiguous
gpt_hdr:        resb    512
gpt_entries:    resb    GPT_ENTRY_SECTORS * 512

; The home image's state (HOME.md): whether there is one, its table in
; RAM, which entries are valid, how many, and the next free sector.
        alignb  16
home_present:   resd    1
home_count:     resd    1
home_next:      resd    1
launch_home:    resd    1               ; 1 while run_app serves a home launch
home_valid:     resb    HOME_ENTRIES
        alignb  16
name_buf:       resb    APP_NAME_MAX    ; a typed name, NUL-padded, for the lookups
        alignb  512
home_table:     resb    HOME_TABLE_SECTORS * 512

; The line a home message is built in, and the build home_undo sets
; aside while it swaps two (SHA-256's working state is the loader's now,
; and so is sha_tail, which undo borrowed before ring 8a).
        alignb  16
say_buf:        resb    128
undo_build:     resb    HB_BYTES

        alignb  512
sector_buf:     resb    512             ; one sector, for the notebook's reads
rec_buf:        resb    512             ; the record being written

; The notebook's state and the line being typed. One owner - the BSP.
        alignb  16
nb_count:       resd    1               ; valid records found or written
nb_next:        resd    1               ; the sector the next note goes to
line_len:       resd    1               ; bytes typed since the prompt
        alignb  16
line_buf:       resb    512             ; NOTE_MAX of them used at most

; The NIC: its address, its two queues' rings, its receive buffers and the
; one transmit buffer. Rings 4 KB aligned - more than the spec's 16/2/4 -
; so each sits in its own page and none straddles anything.
        alignb  16
nic_mac:        resb    6
        alignb  4096
nic_rx_desc:    resb    VQ_MAX * 16
        alignb  4096
nic_rx_avail:   resb    6 + VQ_MAX * 2
        alignb  4096
nic_rx_used:    resb    6 + VQ_MAX * 8
        alignb  4096
nic_tx_desc:    resb    VQ_MAX * 16
        alignb  4096
nic_tx_avail:   resb    6 + VQ_MAX * 2
        alignb  4096
nic_tx_used:    resb    6 + VQ_MAX * 8
        alignb  4096
nic_rx_bufs:    resb    NIC_RX_BUFS * NIC_RX_BUF
nic_tx_buf:     resb    NIC_RX_BUF

; The e1000e (WIRE.md): which driver owns the NIC, the function's BDF and
; BAR0, the two legacy rings each in its own page, and the ring indices.
        alignb  16
nic_kind:       resd    1
e1k_bdf:        resd    1
e1k_found:      resd    1
e1k_idx:        resd    1               ; index into e1k_ids of the NIC chosen (item 18)
e1k_rx_head:    resd    1
e1k_tx_idx:     resd    1
        alignb  16
e1k_bar:        resq    1
; The serial monitor's line, and the descriptor that timed out (item 20).
mon_txd:        resq    1
mon_line:       resb    MON_LINE_MAX
        alignb  4096
e1k_rx_ring:    resb    E1K_RX_DESCS * E1K_DESC
        alignb  4096
e1k_tx_ring:    resb    E1K_TX_DESCS * E1K_DESC

; The wire's state: the broker's MAC once ARP has answered, and the IPv4
; identification counter.
        alignb  16
broker_mac:     resb    6
        alignb  4
broker_mac_ok:  resd    1
ip_ident:       resw    1

; TCP: the connection block, the response stream assembled by its length
; prefix, the request frame kept for retransmission, the pseudo-header
; scratch, and the next source port.
        alignb  16
tcb:            resb    TCB_SIZE
rx_len:         resd    1               ; bytes of the response stream so far
next_port:      resw    1               ; 0 until the first question
        alignb  16
pseudo_hdr:     resb    12
send_ptr:       resq    1
send_len:       resd    1
send_want:      resd    1
req_len:        resd    1
        alignb  16
req_buf:        resb    4 + 512         ; the request frame: length, then bytes
        alignb  16
rx_stream:      resb    4 + 4096        ; a question's response frame as it arrives
        alignb  16
rx_dst:         resq    1               ; where the current response is assembled
rx_max:         resd    1               ; the most it may hold, prefix included
rx_deadline:    resd    1               ; breaths allowed for the whole response
        alignb  16
grow_buf:       resb    1 + 512         ; the grow request's text: the marker, then the body

; The clock: the TSC's rate per millisecond and its reading at boot.
        alignb  16
tsc_per_ms:     resq    1
tsc_boot:       resq    1
saved_rsp:      resq    1               ; the loader's stack pointer across a component
enter_stamp:    resq    1               ; the last Enter's key stamp, until its prompt
t_disk:         resq    1               ; the TSC when a disk request was posted
t_wire:         resq    1               ; the TSC when an exchange began

; The molt, the seed's half (PARTS.md): everything a part is given and
; everything its upcalls write - the service tables, the raw ring, the
; comparison's queues, the live key queue, the part region and its DMA pool
; - with this boot's counts and the seed's own line buffers. Never in
; LOADER_STATE.
        alignb  16
cnt_kb:         resd    1               ; keyboard bytes fed to the part
cnt_pk:         resd    1               ; packets (shadow: the generic's from bytes fed; live: the part's)
cnt_d:          resd    1               ; disagreements
cnt_dnotes:     resd    1
part_events:    resd    1               ; the part's events this boot, keys and packets
orders_on:      resd    1               ; ring 8b: the notebook held a molt note at boot
order_typing:   resd    1               ; an order is at the keys
order_i:        resd    1
order_body_len: resd    1
restart_pending: resd   1
                alignb  8
restart_at:     resq    1               ; the TSC of the reset
order_last_key: resq    1               ; the TSC of the last key handle_key took
order_body:     resb    48
order_out:      resb    80
tsc_t0:         resq    1
                alignb  4
tsc_gen:        resd    1024            ; the generic's cycles per byte, this boot
tsc_part:       resd    1024            ; the part's
gen_events:     resd    1               ; the generic's events this boot
cmp_ended:      resd    1               ; shadow: the raw ring overflowed, the comparison is over
cmp_end:        resd    1               ; ... at this sequence number, the first byte not given to the part
disc_seq:       resd    1               ; finish_line's discard point (shadow)
raw_head:       resd    1               ; free-running: the ring holds RAW_N entries
raw_tail:       resd    1
raw_seq:        resd    1               ; the next raw sequence number
fed_seq:        resd    1               ; the last fed to the part, +1
gen_kfront:     resd    1               ; the generic's keyboard frontier: seq+1 of the last popped byte
gkq_head:       resd    1
gkq_tail:       resd    1
gmq_head:       resd    1
gmq_tail:       resd    1
pkq_head:       resd    1
pkq_tail:       resd    1
pmq_head:       resd    1
pmq_tail:       resd    1
lkq_head:       resd    1
lkq_tail:       resd    1
feed_tag:       resd    1               ; the raw entry being fed
dma_used:       resd    1               ; pages the part's pool has given
hip_entry:      resd    1               ; home_install_part's entry
thr_tmp:        resd    3               ; a build's threshold: boots, keys, packets
        alignb  16
l_buf:          resb    160             ; a console line, a refusal, a part's serial line
note_text:      resb    160             ; a machine note being built
mirror_buf:     resb    176             ; a note's molt: mirror
hex_buf:        resb    32              ; a build's first 16 hex
        alignb  16
svc3_live:      resb    80              ; ABI 3's tables
svc3_shadow:    resb    80
raw_ring:       resb    RAW_N * RAW_ENTRY
kbd_seq:        resd    KBD_RING_SIZE   ; the raw sequence of each keyboard ring byte
gkq:            resb    EQ_N * EQ_ENTRY ; the generic's keys
gmq:            resb    EQ_N * EQ_ENTRY ; the generic's packets
pkq:            resb    EQ_N * EQ_ENTRY ; the part's keys
pmq:            resb    EQ_N * EQ_ENTRY ; the part's packets
lkq:            resb    LKQ_N * 16      ; live: the part's keys for the main loop

; The part region ("Where a part runs"): writable, executable
        alignb  4096
part_region:    resb    PART_MAX
        alignb  4096
dma_pool:       resb    DMA_POOL_PAGES * 4096

; Ring 8d: the disk slot's own region, pool and table, and the buffers its turns are given
; (B: the part's) or that the old driver reads into beside them (A). Never in LOADER_STATE.
; Item 17's second review, finding 1(a): the part's (its region, its pool, sw_b, gate_b)
; first, then a whole page touched by nobody, then the old driver's (sw_a, gate_a, fp_buf,
; key_tmp), so a part that runs past a buffer it was given reaches no repair's source.
        alignb  4096
part_region_disk: resb  PART_MAX
        alignb  4096
dma_pool_disk:  resb    DMA_POOL_PAGES * 4096
sw_b:           resb    SWEEP_CHUNK * 512       ; a sweep chunk, the part's
gate_b:         resb    512                     ; a shadowed real read, the part's
        alignb  4096
disk_gap:       resb    4096                    ; the gap: never read or written
sw_a:           resb    SWEEP_CHUNK * 512       ; the same chunk, the old driver's
gate_a:         resb    512                     ; the old driver's read-back and second read
fp_buf:         resb    512                     ; a fingerprinted sector, read for its check
key_tmp:        resb    4 * 512                 ; germos disk reset's key sectors, before
        alignb  16
svc3_disk:      resb    80
dma_used_disk:  resd    1
serial_lines_disk: resd 1
sw_chunk:       resd    1               ; the sweep's next chunk
sw_ended:       resd    1               ; the sweep ended, whole or stopped, and its line is out:
                                        ; 1 on the turn it ended, 2 from the next (part_loop)
hold_pending:   resd    1               ; germos tco hold: its 45 s run
link_said:      resd    1               ; the ahci: line is decided (link_line)
order_heard:    resd    1               ; an order line was read this boot (order_poll)
        alignb  8
sw_old_tsc:     resq    1               ; the sweep's two sides, port start-ups included
sw_part_tsc:    resq    1
hold_at:        resq    1

; Ring 9b (stage9/HANDS.md): the serial line, the hands' state, look's copy.
hl_len:         resd    1               ; the serial line's bytes so far, counted to HND_BUF + 1
hl_kind:        resd    1               ; HK_*: the hand prefix it begins with, or 0
hl_dead:        resd    1               ; it agrees with no hand prefix: no 20 ms waits
hl_ready:       resd    1               ; a line ended in the linger: answered at the next turn's top
hl_budget:      resd    1               ; the turn's bytes left
hands_off:      resd    1               ; 6.4
hand_valid:     resd    1               ; the handoff is valid (8.7)
look_next:      resd    1               ; a look going out: its next row + 1, or 0
look_cols:      resd    1
look_rows:      resd    1
hand_len:       resd    1               ; the hand line's length, as hand_line received it
hand_typing:    resd    1               ; 6.3: the key handle_key acts on is the hands'
hand_full:      resd    1               ; handle_key did not take a hands' printable: the line is full
hand_refused:   resd    1               ; a hands' key met a word of 6.3
line_hands:     resd    1               ; 6.1: the prompt line's first byte was the hands' (while line_len > 0)
hk_nn:          resd    1               ; the keys order: its NN, its keys, the next one
hk_n:           resd    1
hk_i:           resd    1
hk_last_valid:  resd    1               ; step 2: a keys order was answered with its own answer
hk_last_nn:     resd    1
hk_last_len:    resd    1
hk_keys:        resb    32
hk_last:        resb    64              ; that answer's text
        alignb  8
hand_t0:        resq    1               ; when the hand line being answered began to be acted on
human_tsc:      resq    1               ; the TSC of the last human byte after the ready line, or 0
hl_since:       resq    1               ; the TSC at this turn's start: a human byte after it waits (owner_waits)
hl_end:         resq    1               ; the TSC at which a turn's waits for a line, or the linger, end
hand_word_until: resq   1               ; the strip's word shows while the glass core's clock is below it
hand_copy:      resb    64              ; the handoff, as read
hl_buf:         resb    HND_BUF
ans_buf:        resb    ANS_BUF
look_copy:      resb    LOOK_CELLS

; Ring 9b item 7: the seed's side. The five 512-byte buffers are the only ones
; the new code gives disk_gate but flush_buf: 16-aligned, so even.
        alignb  16
sd_buf:         resb    512             ; sector 0, a put's bytes, a header, the hash's sectors
sd_back:        resb    512             ; seed_write's read-back: always another buffer than the one written
sd_copy0:       resb    512             ; the record's copies, read at this order
sd_copy1:       resb    512
sd_rec:         resb    512             ; the record being written
sd_tail:        resb    128             ; the hash's last one or two blocks
sd_up_sha:      resb    32              ; the upload's SHA-256, from seed begin
sd_found:       resb    32              ; the SHA-256 seed end found on the disk
sd_end_ans:     resb    64              ; seed end's answer, for the same end again
        alignb  8
sd_new:         resq    1               ; the newest copy's buffer, sd_copy0 or sd_copy1
sd_ready_tsc:   resq    1               ; the ready line's TSC: the five minutes count from it
sd_ok:          resd    1               ; seed_record found the record usable at this order
sd_first:       resd    1               ; the partition's first LBA and length, from the handoff,
sd_len:         resd    1               ; both 0 unless seed_record is reading or found it usable
sd_new_idx:     resd    1               ; the newest copy's number, 0 or 1
sd_up_valid:    resd    1               ; this boot's one upload (5.4): there is one
sd_up_ended:    resd    1               ; its seed end answered seed: end
sd_up_place:    resd    1               ; 1 to 3
sd_up_len:      resd    1               ; 1 to SEED_CAP
sd_up_n:        resd    1               ; its sectors, 1 to 2,047
sd_end_len:     resd    1
sd_watch:       resd    1               ; the handoff says try: five_check watches the clock
sd_kept:        resd    1               ; seed: kept answered this boot
sd_five:        resd    1               ; seed: not kept said this boot

; The obs page (GLASS.md, "The obs page"): one page, page-aligned, its
; address on line fourteen.
        alignb  4096
obs_page:       resb    4096

; The component region (the COMP_* layout at the top of the file): a grow
; response lands here from +28, and a component runs from +64. Page-aligned
; BSS, so the loader zero-fills it and the identity map already covers it.
        alignb  4096
comp_region:    resb    COMP_REGION_SIZE

; The loader's state (stage8/loader.asm): one page-aligned block, writable,
; never handed to a part (PARTS.md, "The read-only floor").
        LOADER_STATE

; Page tables. 4 KB alignment is architectural, not a preference.
        alignb  4096
pml4:           resb    4096
pdpt:           resb    4096
pd_tables:      resb    4 * 4096        ; four directories, 2048 entries in all
image_pt:       resb    4096            ; the image's 2 MB page as 4 KB pages (text_split)
spare_pages:    resb    SPARE_PAGES * 4096      ; for map_mmio_2m
bss_end:

bss_size        equ     bss_end - bss_start
data_virt_size  equ     bss_end - data_start
image_size      equ     ((bss_end - $$) + SECT_ALIGN - 1) & ~(SECT_ALIGN - 1)
