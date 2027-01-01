# Ring 9a — GermOS starts from its own disk · spec and plan in one

Written by the orchestrator, 1 January 2027, on the owner's word of that day: GermOS boots from the HP's internal disk, first in the
agreed order of work; build it now. Small on purpose: no change to the seed, no new part, no real model call.

## What it proves

**The HP starts GermOS with no stick in it.** Done when:
1. with every stick out, the HP's power button brings GermOS to `S7: keyboard ready`, twice in a row, and once after `germos restart`;
2. every note and home entry from before is there: byte for byte at the end of `install`, by GermOS's own count at each start from the disk, and by
   `bootdisk.py check` the next time the live Ubuntu runs;
3. a USB stick still comes first, so the stick is the rescue key (shown by the Ubuntu stick's menu after a restart with the
   stick in, straight after the first start from the disk; both GermOS copies look the same);
4. the owner's word.

## What it starts from

- Seed 4, `BOOTX64.EFI` 73,728 bytes, sha256 `718f54c9…fcee`, in `stage8/out/release-8d/`. **The same file goes on the disk, unchanged.**
- The HP's disk: SATA, AHCI port 0, 488,397,168 sectors of 512 bytes; GermOS's table (stage7/DISK.md): entry 0 notes, LBA 2048, entry 1 home,
  LBA 34816, each 32,768 sectors. So GermOS uses LBA 0 to 67,583 and the last 33. The rest is unused.
- `gpt_validate` in `stage8/loader.asm` accepts a third entry inside the usable range, and needs the two GermOS types. Read, not yet shown.
- The firmware starts USB first, then its own disk (the owner's setting). It starts EFI/BOOT/BOOTX64.EFI from a stick. **What it does with an
  internal EFI partition is not known.** That is the ring's one real risk, and only the HP can answer it. The researcher, 1 January: no report settles
  it for the 8300; HP's own paper (c03857419, naming the 8300) says the firmware follows its boot order and that an operating system may add
  entries; laptops of the family start only `bootmgfw.efi`; no report of a rule about the partition's place or size. The start menu (F9) has **Run UEFI
  Application**, which starts any .efi file by hand.
- The HP's disk may be wiped if it must (the owner, 26 December). Copies of everything up to 1 January, 12:20, are on mlrig and on the card.

## The shape

**The third partition.** GPT entry 2, type EFI system partition, LBA **69,632** (34 MiB) to **200,703**: 131,072 sectors, 64 MiB, FAT32, as the
stick's. Entries 0 and 1, the disk GUID and every other field stay byte for byte; only entry 2, the array's CRC and the header's CRC change, in
both tables. In the partition: `EFI/BOOT/BOOTX64.EFI`, and the same bytes again as `EFI/Microsoft/Boot/bootmgfw.efi`, because firmware of this age is
often reported to look only there on an internal disk. Nothing of Microsoft's is used; it is a file name.

**The tool, `stage9/bootdisk.py`.** Python 3, standard library only, so that the live Ubuntu runs it as it is. It works the same on a disk and on a
plain file, so the twin tests the very code that runs on the HP. The whole table depends only on the disk's size (DISK.md), so the tool
knows the exact old and the exact new bytes of every piece. It never guesses and never mends anything else. Three words:
- `check DISK`: reads only. Every piece is old, new, or wrong: GermOS's disk without the boot partition, with it, half-way, or not ours, and why.
- `install DISK --esp IMAGE`: goes on only if every piece of both tables is exactly old or exactly new, both stores carry their own marks, and the disk is
  not removable, not on USB, not in use. It opens the disk for itself alone (O_EXCL) and holds it to the end. Then, each step synced and read back past
  the cache before the next, and a piece already new is left alone:
  (1) a copy of LBA 0 to 67,583 to LBA 1,048,576 on the same disk, in the empty part, and its sha256 said; a whole copy from an earlier, stopped run is
  kept when the tables are half-way; (2) the image to LBA 69,632, which no table names yet; (3) the backup array; (4) the backup
  header; (5) LBA 0 to 7 in one 4 KiB write, as only LBA 1 and 2 change there. Last, LBA 2,048 to 67,583 is compared with the copy: not one byte may differ.
- `remove DISK`: both tables back to the exact old bytes, in the same way and the same order. The partition's sectors and the copy stay.
- **A stop after any single write is finished by running the same word again.** One plain line a step; the last line is PASSED, or STOPPED and why.

**The firmware's own list.** With Legacy off, HP's paper shows only USB, Windows Boot Manager and the network under UEFI sources, so this entry may well be
the main road. In the same visit, after a PASSED install: one entry named GermOS for partition 3's `EFI/BOOT/BOOTX64.EFI`, made with
`efibootmgr --create-only`, then put **right after the last USB entry** in the boot order. Every number that was in the order stays in it, and the order is read
back; if it reads back otherwise, the old order is written again. The list before and after is kept.

**The day, for the owner.** One visit: the Ubuntu stick in, the desktop, the same one line as before in the black window, and from there
`stage8/hp-helper.py`'s way of working over the cable, as a new `boot` round, with one paste on mlrig: `bash ~/Projects/germos/stage9/day/boot`. No card:
the copy is on the HP's own disk, and 1 January's copies are on mlrig. Then the Ubuntu stick out, and the power button once.

**If the HP does not start from its disk:** the stick still works and nothing is lost. Then, the owner at the HP: F9, and the disk or the GermOS entry in the
list; F9, Run UEFI Application, which shows whether the file itself starts from the disk; F10, whether a boot source is greyed out.

## Decisions (the orchestrator's, the owner told)

1. The seed is not touched. **But pulling the stick no longer keeps GermOS off, and that was ring 8d's guard.** After a bad note was found
   (`disk_unrepairable`), the next start does not refuse: new notes would go over older ones behind the bad one. So the rule from now on: after any line with
   "Remove the GermOS stick now", or a failed closing check, the HP is switched off and started **only with the Ubuntu stick in**
   (F9, until the HP has shown that a stick comes first); then `bootdisk.py remove`, which touches no note, and only then the copy: hp-copy.sh leaves the disk
   read-only, and `remove` could not follow it. HP-9a.md says it, and every later ring that tries a part which writes begins its day with `remove`.
2. No second copy of the seed on the disk, and no updating over the network, in this ring. That is ring 9b: GermOS writes its own boot partition, with the
   old seed kept beside the new one.
3. The closing check of ring 8d compares the tables at both ends, so it will call this change different. From this ring on, the saved copy after
   `install` is the new opening copy.

## The plan

1. **The tool and the twin**, one builder item.
   - `stage9/bootdisk.py`, and `stage9/checkboot.py`, its checks: every refusal; `install` judged byte for byte by a second, independent making of the table (and by
     a standard partition checker where the machine has one); a stop planted after every single write and inside the 4 KiB one, each finished by the same
     word, and judged **offline, by exact bytes**, because OVMF mends one table from the other before GermOS runs; `remove` gives the first bytes back.
     Test disks: one made by seed 4 itself on a sparse disk of the HP's size; one holding the area of 1 January's closing copy (the orchestrator puts it in
     `/srv/germos/inputs/hp-8d/`); a table that is not ours, a blank disk, a foreign third entry, a wrong AlternateLBA.
   - The twin, with OVMF: no stick, GermOS starts from the disk by EFI/BOOT/BOOTX64.EFI; by a boot entry for `bootmgfw.efi` with the first file taken away (OVMF
     does not look there by itself); notes typed before the install are there after it, and after three more starts, one by `germos restart`.
     With the stick in too, and USB first in the order, the stick wins: shown by a mark in one of the two copies of the file, in the twin only.
2. **The day**, one builder item: the `boot` round in the helper, `stage9/day/boot`, `stage9/HP-9a.md` with one step per line, rehearsed against the replay, then on the real
   Ubuntu in the trial machine.
3. **The HP day**, then the closure.

Reviews: this document (the reviewer, 1 January: CONCERNS, six findings, all answered above); item 1's code (the reviewer, 1 January: CONCERNS,
ten points, ruled on in item 2's brief); item 2's words.

**Approved by the orchestrator, 1 January 2027** (the owner's ruling 2 of 29 November 2026).

**CLOSED 1 January 2027, by the owner's word.** What the HP showed is in HANDOVER.md, 1 January 2027, 18:45.
