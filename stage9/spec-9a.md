# Ring 9a — GermOS starts from its own disk · spec and plan in one

Written by the orchestrator, 1 January 2027, on the owner's word of that day: GermOS boots from the HP's internal disk, first in the
agreed order of work; build it now. Small on purpose: no change to the seed, no new part, no real model call.

## What it proves

**The HP starts GermOS with no stick in it.** Done when:
1. with every stick out, the HP's power button brings GermOS to `S7: keyboard ready`, twice in a row, and once after `germos restart`;
2. every note and home entry from before is there, byte for byte;
3. with the GermOS stick in, the HP still starts from the stick: the stick is the rescue key;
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
plain file, so the twin tests the very code that runs on the HP. Three words:
- `check DISK`: reads only. Says whether the disk is GermOS's, with or without the boot partition, or neither, and why.
- `install DISK --esp IMAGE --save DIR`: refuses unless `check` says GermOS's disk without the boot partition, with entries 2 to 127 zero, both
  tables valid and agreeing, size and disk GUID as expected, no partition mounted or held, and not removable or on USB. Then, each step synced and
  read back past the cache before the next: (1) saves LBA 0 to 67,583 and the last 33 into `DIR`, with a sha256; (2) writes the image to
  the new partition's place, which no table names yet; (3) the backup array, the backup header; (4) the first array and the first
  header. Last, it reads LBA 2,048 to 67,583 again: not one byte may have changed.
- `remove DISK`: entry 2 back to zero in both tables, which must give the exact bytes `install` found. It leaves the partition's sectors.
- **A stop between any two writes must leave a disk that `install` or `repair` can finish.** The dangerous moment is between the first array and the
  first header: the table is then torn, and GermOS refuses such a disk without writing to it. `repair DISK` rebuilds the first table from the valid
  backup, and only when notes and home have their own marks at their places. It prints one plain line per step, and a last line PASSED or STOPPED with a reason.

**The firmware's own list.** In the same visit, after a PASSED install: one entry named GermOS for partition 3's `EFI/BOOT/BOOTX64.EFI`, made with
Ubuntu's `efibootmgr --create-only` and then put **last** in the boot order, never first, so that the stick still wins; the list printed before and after and
kept. If it does not hold, that is noted and the day goes on: the two file paths are the main road, this is the spare.

**The day, for the owner.** One visit: the Ubuntu stick in, the desktop, the same one line as before in the black window, and from there
`stage8/hp-helper.py`'s way of working over the cable, as a new `boot` round, with one paste on mlrig: `bash ~/Projects/germos/stage9/day/boot`. No card. Saved
copy: into the live Ubuntu's memory and onto mlrig before the first write. Then the Ubuntu stick out, and the power button once.

**If the HP does not start from its disk:** the stick still works and nothing is lost. Then, the owner at the HP: F9, and the disk or the GermOS entry in the
list; F9, Run UEFI Application, which shows whether the file itself starts from the disk; F10, whether a boot source is greyed out.

## Decisions (the orchestrator's, the owner told)

1. The seed is not touched. `S8: Remove the GermOS stick now` is no longer the whole truth on a machine that starts from its disk: after that line the
   machine has halted, and another start refuses again and writes nothing. A seed that says it better waits for the next flash.
2. No second copy of the seed on the disk, and no updating over the network, in this ring. That is ring 9b: GermOS writes its own boot partition, with the
   old seed kept beside the new one.
3. The closing check of ring 8d compares the tables at both ends, so it will call this change different. From this ring on, the saved copy after
   `install` is the new opening copy.

## The plan

1. **The twin starts from its own disk.** On a sparse disk of the HP's size with the three-entry table and seed 4's own file: OVMF with no stick starts
   GermOS from the disk; the notes and home mount; notes survive three restarts, `germos restart` included; with the stick in too, the stick wins (boot order
   USB first). Run with each of the two file paths alone. The images are made with a first draft of the table code, in `stage9/out/`.
2. **`stage9/bootdisk.py` and its tests**, `stage9/checkboot.py`: every refusal; the install byte for byte against a second, independent reading of the
   table (and `sgdisk -v` or `sfdisk --verify` where the machine has them); a stop planted after every single write, then `repair` or `install`, then
   GermOS's own rule on the result; `remove` gives the first bytes back; a copy of the HP's own saved area, 1 January's closing copy, as the test disk.
3. **The whole road on the twin**: seed 4 from the stick makes the disk, `install` on it, the stick out, GermOS from the disk with the same notes.
4. **The day**: the `boot` round in the helper, `stage9/day/boot`, `stage9/HP-9a.md` with one step per line, rehearsed against the replay, then on the real
   Ubuntu in the trial machine.
5. **The HP day**, then the closure.

Reviews: this document; item 2's code before it may touch the HP; item 4's words.
