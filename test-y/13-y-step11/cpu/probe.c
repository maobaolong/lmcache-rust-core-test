#define _GNU_SOURCE
#include <time.h>
#include <dlfcn.h>
#include <stdint.h>
static _Thread_local uint64_t begin, outside, calls;
static uint64_t now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000000000ULL+t.tv_nsec;
}
uint64_t detached(void){return outside;}
uint64_t count(void){return calls;}
extern void* PyEval_SaveThread(void);
extern void PyEval_RestoreThread(void*);
void* YyEval_SaveThread(void) {
    void *s = PyEval_SaveThread();
    begin = now();
    return s;
}
void YyEval_RestoreThread(void *s) {
    PyEval_RestoreThread(s);
    if(begin){outside+=now()-begin; ++calls; begin=0;}
}
