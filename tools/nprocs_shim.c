/* LD_PRELOAD shim: make the machine look like it has CS_FAKE_NPROCS CPUs (default 8).
 * gpu1 reports 256 logical CPUs but caps each user at 256 processes+threads (RLIMIT_NPROC), so any library that
 * spawns one thread per core (xatlas, TBB, OpenMP defaults, std::thread::hardware_concurrency users) dies with
 * EAGAIN. glibc's get_nprocs()/sysconf(_SC_NPROCESSORS_*) are what those libraries consult. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/sysinfo.h>

static long fake(void) {
    const char *e = getenv("CS_FAKE_NPROCS");
    long n = e ? atol(e) : 8;
    return n > 0 ? n : 8;
}
int get_nprocs(void) { return (int)fake(); }
int get_nprocs_conf(void) { return (int)fake(); }
long sysconf(int name) {
    static long (*real)(int) = 0;
    if (!real) real = (long (*)(int))dlsym(RTLD_NEXT, "sysconf");
    if (name == _SC_NPROCESSORS_ONLN || name == _SC_NPROCESSORS_CONF) return fake();
    return real(name);
}
