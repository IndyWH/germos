#!/usr/bin/env python3
"""nasm in a box: Landlock, a seccomp filter and limits (ring 8d items 19e, 19f, 19g, 19h and 19i,
the orchestrator's rulings).

    python3 -I broker/nasmbox.py --dir DIR --exe NASM [--require-abi N] -- ARGS...

claude_backend.py runs every nasm call of a grow through this file: the two of grow_part (both
part slots), the two of _grow (the Stage 5 and 6 app path), and box_check's nasm -v before a
grow's first call. The model wrote the source nasm reads, so nasm is treated as code we do not
trust.

Item 19g's rule (the orchestrator's ruling on the fourth review), kept at items 19h, 19i and 20b:
every claim below is stated only as a case of stage8/out/probe8d/item19i/scripts/probe19i.py shows
it (its output is probe19i.out beside it; item 20b ran a copy, every case by the same number, in
stage8/out/probe8d/item20b/), or as item 20b's walk20b.py shows it (walk20b.out there); what no
case shows is marked "by reading" or "not shown". Cases 1 to 154 there are item 19g's probe19g.py
cases by the same numbers; 155 to 193 are item 19h's; 194 to 210 are item 19g's tree cases, which
item 19h moved there; 211 on are item 19i's. Cases 137 and 138 (the acts in this box), 141 (the
filter program) and 156 and 157 (O_TMPFILE, whose child reads its limit by the old getrlimit)
were changed in place by item 19i, each keeping the expectations it still holds.

What this helper does, in order, before it execs NASM with ARGS:
- Refuses, with exit 3, one stderr line starting "nasmbox: refusing to run:", and nothing run, if
  --require-abi asks below 10 (cases 111, 112) or the kernel's Landlock ABI is below the one
  asked (case 110); if --exe is a folder, not an ELF file, or a broken one (cases 114 to 116);
  if DIR holds a file that is not one of BOX_FILES, a link among them, or is a link to a folder
  (cases 117 to 119). Through claude_backend.py the refusal ends the candidate (cases 108, 109),
  the _grow (case 150) or the grow before its first call (cases 23 to 25). An --exe that is a
  link is followed to its file, not refused (case 152). The refusals for a RUNPATH or RPATH, a
  library outside /usr/lib, anything under /usr/local, and a seccomp or Landlock call that
  fails are by reading: nothing here reaches them.
- Makes the outputs nasm writes (OUTPUTS), empty, when missing, after every check has passed
  (a refused run leaves DIR as it was: cases 110 to 112).
- Sets limits. The file limit, 1 MiB and one byte, stops nasm with SIGXFSZ, whose default action
  this helper puts back (cases 79, 75, 67). RLIMIT_NPROC 0 refuses a fork (cases 120, 121, EAGAIN).
  RLIMIT_NOFILE 32 (item 19h): O_TMPFILE opens in DIR, which DIR's WRITE_FILE alone allows, stop
  at descriptor 31 with EMFILE, 29 of them with nothing else open (cases 156, 157; 26 in cases 137,
  138); under item 19g's box, with no such limit, 300 opened, the probe's cap (case 155). The
  least limit at which the helper and nasm run is 6 for -E and -a, 5 for -v, both nasms (case 158).
  The address-space (1 GiB), CPU (60 s) and core limits are set but not driven to their edge.
  Since item 19i nasm cannot set another process's limits: prlimit64 is denied (below), and
  setrlimit (160) acts on the caller alone (by reading). Under ed66118's box prlimit64 set a
  sleeper's RLIMIT_NOFILE to 64 (case 302); a CPU limit set that way on any process of the account
  would have had the kernel kill it (the sixth review's point 4; by reading).
- Sets no-new-privileges, then installs one seccomp filter (x86-64 only), then applies one
  Landlock ruleset, then enters DIR (case 120: the working directory is DIR).
- The seccomp filter returns EPERM for 47 calls: socket, socketpair, io_uring_setup,
  io_uring_enter, io_uring_register, chmod, fchmod, fchmodat, fchmodat2, chown, fchown, lchown,
  fchownat, utime, utimes, futimesat, utimensat, setxattr, lsetxattr, fsetxattr, setxattrat,
  removexattr, lremovexattr, fremovexattr, removexattrat, add_key, request_key, keyctl, (item
  19h) file_setattr, and (item 19i) access, faccessat, faccessat2, readlink, readlinkat,
  prlimit64, shmget, shmat, shmctl, msgget, msgsnd, msgrcv, msgctl, semget, semop, semtimedop,
  semctl and mq_open; for every call numbered at or above the x32 bit; and for every call of any
  architecture but x86-64. Every other call is allowed: see "Not stopped" below.
  - Shown by the kernel (cases 137, 138, with both nasms' needs): a TCP, MPTCP, ICMP and unix
    socket(), socketpair(), the three io_uring calls, Python's chmod, utime, chown, setxattr and
    removexattr of the marker outside DIR and chmod of a file in DIR, add_key, keyctl, and
    file_setattr of the marker (NODUMP): each EPERM; the marker's mode, times and flags
    unchanged. Under item 19f's box the same MPTCP connect to a TCP listener outside DIR, the
    ICMP socket, io_uring_setup, chmod and utime all succeeded (case 136), and under item 19g's
    box file_setattr set the marker's NODUMP flag (case 155): the routes were real. Item 19i:
    access, faccessat and faccessat2 of the marker, readlink and readlinkat of a link outside
    DIR, prlimit64 on another process of the account (its limit unchanged), shmget, msgget,
    semget, IPC_RMID of a segment made before the box (it survives; the probe removes it) and
    mq_open: each EPERM. Under ed66118's box each of those succeeded but mq_open, which Landlock
    already refused there (EACCES: a queue is a file of the mqueue filesystem) (case 302).
  - What item 19i's file calls hold (cases 221 to 252: the box alone, no host check, both nasms,
    a real file outside DIR, namely the marker, /usr/lib/os-release and a link to the marker,
    against two missing ones). %iffile, %ifnfile, %eliffile, %elifnfile, %isfile(), %isnfile(),
    %realpath(), %pathsearch, %ipathsearch and %pathsearch() answered by the path under ed66118's
    box (NASM 3.02 asks with faccessat; %realpath() named the link's target), and give the same
    exit code, text and messages for all five here. %depend, %depend(), %include, %require and
    [map gave the same for all five in both boxes (%depend opens nothing; nasm sets ENOENT itself
    when an %include or %require is not found; a %require not found says nothing). Each name
    built out of claude_backend.py's first filter's sight, through assemble(): the same for all
    five here (cases 257 to 286). incbin does not: see "Not stopped".
  - What needs item 19i's 18 calls (cases 287, 288: a trial filter whose deny kills). Of the 18,
    a run of nasm makes access and prlimit64 alone, for -v, -E and -a, both nasms; the helper
    after the box closes makes neither. By reading glibc 2.44, the loader's access is its check
    for /etc/ld.so.preload, and libc's start asks its own RLIMIT_STACK with prlimit64; refused,
    the loader reads no preload list and libc takes its default stack size, and no thread can be
    made (RLIMIT_NPROC 0). nasm asks its stack limit too (nasmlib/rlimit.c's getrlimit, which
    glibc makes with prlimit64): refused, it learns no limit and keeps its default eval depth
    instead of one cut to the stack (asm/nasm.c:211-218; by reading). With all 18 refused both nasms run: the 34 sources byte for byte
    (cases 122, 123), and every gate's grow.
  - Shown only by running the filter program on struct seccomp_data in Python (case 141): EPERM
    for each of the 47 numbers, five x32 numbers and four i386 calls; nasm's own calls allowed.
    The kernel cannot show the x32 or i386 answer in the builder's unit, whose own filter kills
    the process first (cases 139, 140: SIGSYS).
  - The 47 numbers are those of /usr/include/asm/unistd_64.h, the 7.1 kernel headers, whose last
    number is 471 (cases 141, 303). Item 19h's "Linux 7.3's unistd_64.h (to its last number,
    471)" was untrue (the sixth review's point 2): the running kernel is 7.3.9, whose own table
    goes to 472 (fchroot) as the reviewer read it; that table is not readable in the builder's
    unit (Permission denied, case 303). An x86-64 call's number is never reused, so a later table
    only adds numbers (by reading).
  - Every call in that 7.1 table with chmod, chown, utime, setxattr, removexattr or setattr in
    its name is in the list but mount_setattr (a mount's attributes), mq_getsetattr (a message
    queue's flags) and sched_setattr (a process's scheduling) (case 159). Calls that change a
    file's flags or times by other names are in "Not stopped".
- The Landlock ruleset handles every right of ABI 1 to 10: file rights 0 to 16, network rights
  0 to 3, both scopes; whatever no rule allows is denied. Its rules: NASM and its loader, read
  and execute, each by its exact path; each library NASM links, read alone, by its exact path in
  /usr/lib; DIR, read, list, write and truncate (no MAKE_REG, no REMOVE_FILE since item 19g).
  - Shown (cases 120, 121, on sockets made before the box closed, so Landlock's answer shows
    apart from seccomp's): reading the repo, the marker outside DIR, /usr/lib/os-release, a
    library nasm does not link and a file under /usr/local, listing /usr/lib or the folder
    above, and writing outside DIR: EACCES. A unix socket by its path outside DIR, stream and
    datagram, UDP send, connect and bind, TCP bind and connect: EACCES; an abstract unix socket
    and a signal to the parent: EPERM. Executing /usr/bin/python3: EACCES. Reading nasm, its
    loader and its libraries, and writing in DIR: allowed.
  - Shown (cases 135, 137, 138): nasm cannot make a new file in DIR ("unable to open output
    file"); a new file, a removal and a new folder in DIR are refused, EACCES.
- Execs NASM with an empty environment (cases 73, 74: %ifenv and %! see none), argv[0] "nasm".

Not stopped. The seccomp filter refuses its 47 calls alone and allows every other; Landlock and
the limits do not hold all of the rest. Item 19g's "anything else allowed (Landlock and the limits
hold the rest)" was untrue (the fifth review's point 4). Each item is shown by the case named, or
marked "by reading":
- Another process of the same account: sched_setaffinity (to one CPU), setpriority (nice 7) and
  ioprio_set (the idle class), each allowed, and the first two read back changed from outside
  (cases 137, 138). Landlock's signal scope covers signals alone. sched_setscheduler,
  sched_setparam and sched_setattr on such a process, by reading. prlimit64 is denied since item
  19i.
- IPC: SysV IPC's calls are denied since item 19i but shmdt (67), which has nothing to detach (by
  reading). A POSIX queue cannot be opened (mq_open), but mq_unlink removes a queue of the
  account's by its name: one made before the box (cases 137, 138). mq_timedsend,
  mq_timedreceive, mq_notify and mq_getsetattr need a queue's descriptor (by reading).
- Reading a file's metadata by path outside DIR: stat, getxattr, listxattr and file_getattr
  (cases 137, 138); lgetxattr, fgetxattr, llistxattr, flistxattr, getxattrat, listxattrat, statx
  and newfstatat, by reading. Landlock does not check them. access, faccessat, faccessat2,
  readlink and readlinkat are denied since item 19i. One ordinary route of nasm's goes through
  stat: nasm -a sizes an incbin's file with stat before it opens it, so an incbin of a file
  outside DIR fails with "unable to open file" and one of a missing file with "unable to get
  length of file" (cases 235, 251). nasm -a reads only the text claude_backend.py checked, where
  an incbin is refused, the same words for each path (cases 253, 254).
- Walking a path: Landlock judges the file opened, not the folders a path passes through. A
  %include of <a folder outside DIR>/../../proc/self/cwd/source.bin opens DIR's own empty file
  when the folder exists and fails when it does not, so whether any folder the account may
  search exists comes back, through assemble() too (ok against refused) when the %include is
  built out of the first filter's sight (cases 255, 256: not closed; reported at item 19i).
  It is more than one bit a call (the seventh review's point 1; item 20b, walk20b.out). A
  %require that finds no file says nothing, so one source can walk as many exactly guessed
  folder names as fit in the box's 60 s of CPU: 2,000 missing names took about 0.05 s through
  assemble() here, -E and -a together, wall clock, both nasms; how many fit before the limit is
  not shown. A %require of <folder>/<.. to />/proc/self/cwd/source.asm reads the source back
  in when the folder is there, and a %ifndef at the top counts the reads: one source walking two
  names, one there and one not, with the %require built out of the first filter's sight, ends
  `%error walk: 1 0`, and assemble() returns that line as nasm's message, both nasms.
  What it gives: whether a folder of that exact name exists and the account may pass through
  it. What it does not: no file names, no contents, no sizes, no listings, no name not guessed
  (it opens only DIR's own source.asm). Who can read it: the model, through nasm's messages in
  the next call (grow_part feeds them back, at most MESSAGES_FED, 4,096 bytes; for the disk the
  next candidate's prompt carries the last failure); and whoever reads the grow's log, the
  witness's log, or a provenance's failure text, once pushed. As bytes in the blob it does not
  pass: a read that came back leaves -E's %line naming the walked path, which the host refuses,
  so a stored part says at most that none of its names was there. Closing it needs a mount
  namespace (DIR, nasm, its loader and its libraries alone); accepted for mocks by the
  orchestrator at item 19i; at items 27 and 28 the failure text and any saved source are read
  before anything is pushed.
- inotify_add_watch on a file outside DIR (cases 137, 138): Landlock does not check it, and a
  watch tells when the file is opened, read or written for as long as nasm runs (by reading).
- flock on a file nasm can open, through a read-only descriptor (cases 137, 138): advisory, on
  DIR's files and nasm's own (by reading).
- chdir: to / and back (cases 137, 138); Landlock judges each open wherever the working
  directory is (by reading).
- A file's flags by descriptor: FS_IOC_SETFLAGS (an ioctl) set NODUMP on a file in DIR through a
  read-only descriptor (cases 137, 138); FS_IOC_FSSETXATTR likewise, and fcntl's F_SET_RW_HINT,
  by reading. Landlock's IOCTL_DEV right covers device files alone. Any file nasm can open is
  open to them if the account owns it: DIR's files, and the private NASM 3.02's own file, which
  belongs to germos and which nasm may read (by reading; not tried, the probe does not change the
  toolchain). Immutable and append-only need a capability the account does not have (by reading).
- A file's times by writing: write, ftruncate and fallocate change the mtime and ctime of a file
  in DIR (by reading; Landlock keeps writing and truncating to DIR).
- mount_setattr, open_tree_attr, quotactl and quotactl_fd need a capability, and Landlock refuses
  mount changes (by reading). umask changes the process's own mask (by reading).
- Unnamed files: O_TMPFILE in DIR, at most 29 open at once with nothing else open (cases 156,
  157), each up to 1 MiB and one byte. That is not a limit on the number in all (the sixth
  review's point 3): code inside nasm could write one, map a page of it, close the descriptor and
  open another, and the bound is then the size of /tmp, which holds DIR, until the 60 s CPU limit
  or claude_backend.py's 60 s timeout (by reading).
- nasm's loader, which must be allowed to execute, runs any ELF file it can read, inside the
  same process and so the same box: an ELF copied into DIR, and /usr/lib/libc.so.6 that the box
  lets nasm read but not execute (cases 153, 154). Landlock's execute right is checked at
  execve, not when the loader maps a file. A memfd was not tried.
- A socket made before the box closes keeps working where Landlock does not cover it: an MPTCP
  connect to a TCP listener outside DIR, an ICMP echo request (cases 137, 138). nasm is given
  no such socket: claude_backend.boxed_nasm starts this helper with subprocess.run's default
  close_fds, stdin /dev/null and stdout and stderr one unnamed file (by reading).
- nasm reads its own files (itself, its loader, its libraries): a %include of libc is stopped by
  the file limit and claude_backend.py's messages rule, not by this box (case 67).
- What this helper does before the box closes: Python started with -I and an empty environment
  reads nasm's ELF file and the libraries' (by reading). It runs no model text.

Standard library only. No device path is named, opened or needed.
"""

import ctypes
import os
import resource
import signal
import stat
import struct
import sys

SYS_landlock_create_ruleset = 444
SYS_landlock_add_rule = 445
SYS_landlock_restrict_self = 446
LANDLOCK_CREATE_RULESET_VERSION = 1 << 0
LANDLOCK_RULE_PATH_BENEATH = 1
PR_SET_NO_NEW_PRIVS = 38

FS_EXECUTE = 1 << 0
FS_WRITE_FILE = 1 << 1
FS_READ_FILE = 1 << 2
FS_READ_DIR = 1 << 3
FS_REMOVE_DIR = 1 << 4
FS_REMOVE_FILE = 1 << 5
FS_MAKE_CHAR = 1 << 6
FS_MAKE_DIR = 1 << 7
FS_MAKE_REG = 1 << 8
FS_MAKE_SOCK = 1 << 9
FS_MAKE_FIFO = 1 << 10
FS_MAKE_BLOCK = 1 << 11
FS_MAKE_SYM = 1 << 12
FS_REFER = 1 << 13          # ABI 2
FS_TRUNCATE = 1 << 14       # ABI 3
FS_IOCTL_DEV = 1 << 15      # ABI 5
FS_RESOLVE_UNIX = 1 << 16   # ABI 9: connect (or sendmsg) to a unix socket by its path
FS_ALL = (1 << 17) - 1      # every file right of ABI 1 to 10
NET_BIND_TCP = 1 << 0       # ABI 4
NET_CONNECT_TCP = 1 << 1
NET_BIND_UDP = 1 << 2       # ABI 10
NET_CONNECT_SEND_UDP = 1 << 3
NET_ALL = (1 << 4) - 1      # every network right of ABI 1 to 10
SCOPE_ABSTRACT_UNIX_SOCKET = 1 << 0     # ABI 6
SCOPE_SIGNAL = 1 << 1
SCOPE_ALL = (1 << 2) - 1
ABI_NEEDED = 10

RUN_RIGHTS = FS_EXECUTE | FS_READ_FILE          # NASM and its loader: a file rule takes file rights only
LIB_RIGHTS = FS_READ_FILE                       # each library, read alone
# Item 19g (the fourth review's point 5d): no MAKE_REG and no REMOVE_FILE. The outputs are made
# here, empty, before the box closes (OUTPUTS), so nasm only opens, writes and truncates them.
DIR_RIGHTS = FS_READ_FILE | FS_READ_DIR | FS_WRITE_FILE | FS_TRUNCATE

LIB_DIR = "/usr/lib"
NEVER = "/usr/local"
BOX_FILES = ("source.asm", "source.i", "source.bin", "source.err")   # claude_backend.py's names
OUTPUTS = ("source.i", "source.bin", "source.err")                   # made here when missing

# Item 19g (the fourth review's points 1 and 2): one seccomp filter, x86-64 only, installed after
# no-new-privileges and before Landlock's restrict_self. Landlock's TCP rights cover plain TCP
# alone (MPTCP, SMC, SCTP, RDS and ICMP ping sockets are not covered, nor io_uring's own socket
# op), and Landlock cannot restrict chmod, chown, utime, xattrs or the keyring. These calls
# return EPERM; so does every call of any other architecture, and every x32 call number.
SYS_seccomp = 317
SECCOMP_SET_MODE_FILTER = 1
AUDIT_ARCH_X86_64 = 0xC000003E
X32_SYSCALL_BIT = 0x40000000
SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_ERRNO = 0x00050000
EPERM = 1
BPF_LD_W_ABS = 0x20         # BPF_LD | BPF_W | BPF_ABS
BPF_JEQ_K = 0x15            # BPF_JMP | BPF_JEQ | BPF_K
BPF_JGE_K = 0x35            # BPF_JMP | BPF_JGE | BPF_K
BPF_RET_K = 0x06            # BPF_RET | BPF_K
SECCOMP_DATA_NR, SECCOMP_DATA_ARCH = 0, 4       # struct seccomp_data's offsets
DENIED_CALLS = (            # x86-64 numbers, from /usr/include/asm/unistd_64.h (the 7.1 headers)
    ("socket", 41), ("socketpair", 53),
    ("io_uring_setup", 425), ("io_uring_enter", 426), ("io_uring_register", 427),
    ("chmod", 90), ("fchmod", 91), ("fchmodat", 268), ("fchmodat2", 452),
    ("chown", 92), ("fchown", 93), ("lchown", 94), ("fchownat", 260),
    ("utime", 132), ("utimes", 235), ("futimesat", 261), ("utimensat", 280),
    ("setxattr", 188), ("lsetxattr", 189), ("fsetxattr", 190), ("setxattrat", 463),
    ("removexattr", 197), ("lremovexattr", 198), ("fremovexattr", 199), ("removexattrat", 466),
    ("add_key", 248), ("request_key", 249), ("keyctl", 250),
    ("file_setattr", 469),  # item 19h (the fifth review's point 1): inode flags by path
    # Item 19i (the sixth review's point 1): whether a path is there, and where its links lead,
    # which Landlock does not check. NASM 3.02 asks with faccessat (%iffile, %ifnfile, %eliffile,
    # %elifnfile, %isfile(), %isnfile(), %realpath(), %pathsearch, %ipathsearch, %pathsearch()) and
    # canonicalises a name it opened through readlink. The loader calls access for
    # /etc/ld.so.preload and runs on without it.
    ("access", 21), ("faccessat", 269), ("faccessat2", 439), ("readlink", 89), ("readlinkat", 267),
    # Item 19i (point 4): another process's limits (a CPU limit kills it). libc's start asks its own
    # stack limit with prlimit64 and runs on without it; the helper sets the limits before the filter.
    ("prlimit64", 302),
    # Item 19i (point 4): SysV IPC objects, which outlive nasm, and a POSIX message queue's open.
    ("shmget", 29), ("shmat", 30), ("shmctl", 31), ("msgget", 68), ("msgsnd", 69), ("msgrcv", 70),
    ("msgctl", 71), ("semget", 64), ("semop", 65), ("semtimedop", 220), ("semctl", 66), ("mq_open", 240),
)

LIMIT_AS = 1 << 30
LIMIT_CPU_S = 60
LIMIT_FSIZE = (1 << 20) + 1
LIMIT_NOFILE = 32           # item 19h (the fifth review's point 2): nasm needs 6 (item19h/tries19h.out)


def ruleset_attr(fs, net, scoped):
    """struct landlock_ruleset_attr: handled_access_fs, handled_access_net, scoped (u64 each, 24 bytes)."""
    return ctypes.create_string_buffer(struct.pack("<QQQ", fs, net, scoped), 24)


def path_beneath_attr(rights, fd):
    """struct landlock_path_beneath_attr, packed: allowed_access (u64), parent_fd (s32), 12 bytes."""
    return ctypes.create_string_buffer(struct.pack("<Qi", rights, fd), 12)


class Refused(Exception):
    pass


def refuse(why):
    sys.stderr.write("nasmbox: refusing to run: %s\n" % why)
    sys.stderr.flush()
    os._exit(3)


def syscall(libc, *args):
    r = libc.syscall(*args)
    return r, (ctypes.get_errno() if r < 0 else 0)


def seccomp_program():
    """The filter, as struct sock_filter's (code, jt, jf, k): any architecture but x86-64 -> EPERM;
    an x32 number (or any number at or above X32_SYSCALL_BIT) -> EPERM; each of DENIED_CALLS ->
    EPERM; every other call allowed. Landlock and the limits do not hold all of the rest: the
    module's docstring lists what is not stopped (item 19h, the fifth review's point 4)."""
    n = len(DENIED_CALLS)
    deny_at = 5 + n + 1
    prog = [(BPF_LD_W_ABS, 0, 0, SECCOMP_DATA_ARCH),
            (BPF_JEQ_K, 1, 0, AUDIT_ARCH_X86_64),
            (BPF_RET_K, 0, 0, SECCOMP_RET_ERRNO | EPERM),
            (BPF_LD_W_ABS, 0, 0, SECCOMP_DATA_NR),
            (BPF_JGE_K, deny_at - 5, 0, X32_SYSCALL_BIT)]
    for j, (_name, nr) in enumerate(DENIED_CALLS):
        prog.append((BPF_JEQ_K, deny_at - (5 + j) - 1, 0, nr))
    prog += [(BPF_RET_K, 0, 0, SECCOMP_RET_ALLOW), (BPF_RET_K, 0, 0, SECCOMP_RET_ERRNO | EPERM)]
    assert len(prog) == deny_at + 1 and all(0 <= jt < 256 for _c, jt, _f, _k in prog)
    return prog


def install_seccomp(libc):
    """seccomp(SECCOMP_SET_MODE_FILTER, 0, &prog); no-new-privileges must already be set."""
    prog = seccomp_program()
    filters = ctypes.create_string_buffer(b"".join(struct.pack("<HBBI", *f) for f in prog), 8 * len(prog))
    fprog = ctypes.create_string_buffer(struct.pack("<H6xQ", len(prog), ctypes.addressof(filters)), 16)
    r, err = syscall(libc, ctypes.c_long(SYS_seccomp), ctypes.c_uint(SECCOMP_SET_MODE_FILTER), ctypes.c_uint(0), fprog)
    if r < 0:
        raise Refused("cannot install the seccomp filter (%s)" % os.strerror(err))


def abi_version(libc):
    """The kernel's Landlock ABI, or (None, why)."""
    r, err = syscall(libc, ctypes.c_long(SYS_landlock_create_ruleset), None, ctypes.c_size_t(0),
                     ctypes.c_uint32(LANDLOCK_CREATE_RULESET_VERSION))
    if r < 0:
        return None, "Landlock is not available here (%s)" % os.strerror(err)
    return r, None


# ---------------------------------------------------------------- the ELF ---

PT_DYNAMIC, PT_INTERP, PT_LOAD = 2, 3, 1
DT_NULL, DT_NEEDED, DT_STRTAB, DT_RPATH, DT_RUNPATH = 0, 1, 5, 15, 29


def elf_info(path):
    """{'interp', 'needed', 'rpath', 'runpath'} of a 64-bit little-endian x86-64 ELF file, read
    from the file alone (nothing is run). Raises Refused when the file is not one."""
    with open(path, "rb") as fh:
        data = fh.read(64 << 20)
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise Refused("%s is not a 64-bit little-endian ELF file" % path)
    e_machine = struct.unpack_from("<H", data, 18)[0]
    if e_machine != 62:
        raise Refused("%s is not an x86-64 ELF file (machine %d)" % (path, e_machine))
    phoff, = struct.unpack_from("<Q", data, 32)
    phentsize, phnum = struct.unpack_from("<HH", data, 54)
    loads, dyn, interp = [], None, None
    for i in range(phnum):
        p_type, _flags, p_offset, p_vaddr, _paddr, p_filesz = struct.unpack_from("<IIQQQQ", data, phoff + i * phentsize)
        if p_type == PT_LOAD:
            loads.append((p_vaddr, p_offset, p_filesz))
        elif p_type == PT_DYNAMIC:
            dyn = (p_offset, p_filesz)
        elif p_type == PT_INTERP:
            interp = data[p_offset:p_offset + p_filesz].split(b"\0")[0].decode("ascii", "replace")
    info = {"interp": interp, "needed": [], "rpath": None, "runpath": None}
    if dyn is None:
        return info
    tags = []
    for off in range(dyn[0], dyn[0] + dyn[1], 16):
        tag, val = struct.unpack_from("<qQ", data, off)
        if tag == DT_NULL:
            break
        tags.append((tag, val))
    strtab = next((v for t, v in tags if t == DT_STRTAB), None)
    if strtab is None:
        raise Refused("%s has a dynamic section without a string table" % path)
    base = next((off + strtab - va for va, off, size in loads if va <= strtab < va + size), None)
    if base is None:
        raise Refused("%s's string table is outside its loaded segments" % path)

    def string(v):
        return data[base + v:data.index(b"\0", base + v)].decode("ascii", "replace")

    for t, v in tags:
        if t == DT_NEEDED:
            info["needed"].append(string(v))
        elif t == DT_RPATH:
            info["rpath"] = string(v)
        elif t == DT_RUNPATH:
            info["runpath"] = string(v)
    return info


def under(path, top):
    return os.path.commonpath([path, top]) == top


def what_nasm_needs(exe):
    """(the loader's real path or None, [the libraries' real paths]) for the ELF file exe, each
    named exactly. Raises Refused for anything the box will not name: a RUNPATH or RPATH, a
    library not found in /usr/lib by its name, a loader or library outside /usr or under
    /usr/local."""
    first = elf_info(exe)
    interp = None
    if first["interp"]:
        interp = os.path.realpath(first["interp"])
        if not under(interp, "/usr") or under(interp, NEVER):
            raise Refused("nasm's dynamic loader %s is not under /usr (or is under /usr/local)" % interp)
    libs, todo, seen = [], [(exe, first)], set()
    while todo:
        who, info = todo.pop()
        for k in ("rpath", "runpath"):
            if info[k]:
                raise Refused("%s names a library search path (%s %s), which the box does not follow"
                              % (who, k.upper(), info[k]))
        for name in info["needed"]:
            if name in seen:
                continue
            seen.add(name)
            if "/" in name or name in ("", ".", ".."):
                raise Refused("%s needs %r, which is not a plain library name" % (who, name))
            real = os.path.realpath(os.path.join(LIB_DIR, name))
            if not under(real, LIB_DIR) or under(real, NEVER):
                raise Refused("%s needs %s, which is not in %s" % (who, name, LIB_DIR))
            if not os.path.isfile(real):
                raise Refused("%s needs %s, which is not a file in %s" % (who, name, LIB_DIR))
            if real != interp and real not in libs:
                libs.append(real)
            todo.append((real, elf_info(real)))
    return interp, libs


# --------------------------------------------------------------- the rules ---

def add_path(libc, ruleset, path, rights, want):
    """One rule for path, opened O_PATH without following a link; want is 'file' or 'dir', and
    the open object must be that (fstat), or the box refuses."""
    try:
        fd = os.open(path, os.O_PATH | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError as exc:
        raise Refused("cannot open %s for its rule (%s)" % (path, exc.strerror))
    try:
        mode = os.fstat(fd).st_mode
        if want == "file" and not stat.S_ISREG(mode):
            raise Refused("%s is not a regular file" % path)
        if want == "dir" and not stat.S_ISDIR(mode):
            raise Refused("%s is not a folder" % path)
        attr = path_beneath_attr(rights, fd)
        r, err = syscall(libc, ctypes.c_long(SYS_landlock_add_rule), ctypes.c_int(ruleset),
                         ctypes.c_int(LANDLOCK_RULE_PATH_BENEATH), attr, ctypes.c_uint32(0))
        if r < 0:
            raise Refused("landlock_add_rule for %s failed (%s)" % (path, os.strerror(err)))
    finally:
        os.close(fd)


def check_dir(given):
    """DIR's real path; refused unless it is a folder (not a link to one) holding only the box's
    own regular files."""
    try:
        st = os.lstat(given)
    except OSError as exc:
        raise Refused("the work folder %s cannot be read (%s)" % (given, exc.strerror))
    if not stat.S_ISDIR(st.st_mode):
        raise Refused("the work folder %s is not a folder" % given)
    work = os.path.realpath(given)
    for name in sorted(os.listdir(work)):
        if name not in BOX_FILES:
            raise Refused("the work folder holds %r, which is not one of the box's own files" % name)
        if not stat.S_ISREG(os.lstat(os.path.join(work, name)).st_mode):
            raise Refused("the work folder's %s is not a regular file" % name)
    return work


def make_outputs(work):
    """Item 19g: the outputs nasm writes, made here (empty) when missing, so the box need not let
    nasm make or remove a file. O_EXCL and O_NOFOLLOW: nothing is followed or replaced."""
    for name in OUTPUTS:
        path = os.path.join(work, name)
        if not os.path.lexists(path):
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600))


def parse(argv):
    opts, rest = {}, None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--":
            rest = argv[i + 1:]
            break
        if a in ("--dir", "--exe", "--require-abi") and i + 1 < len(argv):
            opts[a] = argv[i + 1]
            i += 2
            continue
        raise Refused("usage: nasmbox.py --dir DIR --exe NASM [--require-abi N] -- ARGS... (got %r)" % a)
    if rest is None or "--dir" not in opts or "--exe" not in opts:
        raise Refused("usage: nasmbox.py --dir DIR --exe NASM [--require-abi N] -- ARGS...")
    return opts, rest


def confine(work_given, exe_given, need=ABI_NEEDED):
    """Everything but the exec: check, limit, rule, restrict, enter DIR. Returns (work, exe).
    Raises Refused. After it returns, this process is in the box (the probe calls it to try
    what nasm cannot be made to try: a socket, an exec, a fork)."""
    if need < ABI_NEEDED:
        raise Refused("--require-abi %d is below %d, the ABI these rules need (RESOLVE_UNIX is ABI 9's, "
                      "the UDP rights ABI 10's)" % (need, ABI_NEEDED))
    work = check_dir(work_given)
    exe = os.path.realpath(exe_given)
    if under(exe, NEVER):
        raise Refused("nasm %s is under /usr/local" % exe)
    try:
        st = os.stat(exe)
    except OSError as exc:
        raise Refused("nasm %s cannot be read (%s)" % (exe, exc.strerror))
    if not stat.S_ISREG(st.st_mode) or not os.access(exe, os.X_OK):
        raise Refused("nasm %s is not an executable regular file" % exe)
    interp, libs = what_nasm_needs(exe)
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype = ctypes.c_long
    abi, why = abi_version(libc)
    if abi is None:
        raise Refused(why)
    if abi < need:
        raise Refused("this kernel's Landlock ABI is %d, below the %d these rules need" % (abi, need))
    if os.uname().machine != "x86_64":
        raise Refused("this machine is %s; the seccomp filter is x86-64's alone" % os.uname().machine)
    make_outputs(work)

    try:
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT_AS, LIMIT_AS))
        resource.setrlimit(resource.RLIMIT_CPU, (LIMIT_CPU_S, LIMIT_CPU_S))
        resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT_FSIZE, LIMIT_FSIZE))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))
        resource.setrlimit(resource.RLIMIT_NOFILE, (LIMIT_NOFILE, LIMIT_NOFILE))
    except (ValueError, OSError) as exc:
        raise Refused("cannot set the limits (%s)" % exc)
    signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    if libc.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise Refused("cannot set no-new-privileges (%s)" % os.strerror(ctypes.get_errno()))
    install_seccomp(libc)

    attr = ruleset_attr(FS_ALL, NET_ALL, SCOPE_ALL)
    ruleset, err = syscall(libc, ctypes.c_long(SYS_landlock_create_ruleset), attr,
                           ctypes.c_size_t(24), ctypes.c_uint32(0))
    if ruleset < 0:
        raise Refused("landlock_create_ruleset failed (%s)" % os.strerror(err))
    try:
        add_path(libc, ruleset, exe, RUN_RIGHTS, "file")
        if interp and interp != exe:
            add_path(libc, ruleset, interp, RUN_RIGHTS, "file")
        for lib in libs:
            add_path(libc, ruleset, lib, LIB_RIGHTS, "file")
        add_path(libc, ruleset, work, DIR_RIGHTS, "dir")
        try:
            os.chdir(work)
        except OSError as exc:
            raise Refused("cannot enter %s (%s)" % (work, exc.strerror))
        r, err = syscall(libc, ctypes.c_long(SYS_landlock_restrict_self), ctypes.c_int(ruleset), ctypes.c_uint32(0))
        if r < 0:
            raise Refused("landlock_restrict_self failed (%s)" % os.strerror(err))
    finally:
        os.close(ruleset)
    return work, exe


def main(argv):
    try:
        opts, rest = parse(argv)
        try:
            need = int(opts.get("--require-abi", ABI_NEEDED))
        except ValueError:
            raise Refused("--require-abi %r is not a number" % opts["--require-abi"])
        work, exe = confine(opts["--dir"], opts["--exe"], need)
        try:
            os.execve(exe, ["nasm"] + rest, {})
        except OSError as exc:
            raise Refused("the box could not exec %s (%s)" % (exe, exc.strerror))
    except Refused as exc:
        refuse(str(exc))
    except BaseException as exc:    # noqa: BLE001 - item 19f: any error at all is a refusal, exit 3
        refuse("an unexpected error in the helper (%s: %s)" % (type(exc).__name__, exc))


if __name__ == "__main__":
    main(sys.argv[1:])
