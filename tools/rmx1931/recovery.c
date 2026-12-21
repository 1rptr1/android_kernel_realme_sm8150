// SPDX-License-Identifier: GPL-2.0-only
/* Freestanding arm64 reboot helper; USB accepts only the fixed recovery token. */
#ifdef HOST_TEST
#include <unistd.h>
static long receive(char *p, long n) { return read(0, p, n); }
static int recovery(void) { return 0; }
#else
static long call(long nr, unsigned long a, unsigned long b,
		 unsigned long c, unsigned long d)
{
	register long x8 asm("x8") = nr;
	register unsigned long x0 asm("x0") = a;
	register unsigned long x1 asm("x1") = b;
	register unsigned long x2 asm("x2") = c;
	register unsigned long x3 asm("x3") = d;

	asm volatile("svc #0" : "+r"(x0) : "r"(x8), "r"(x1), "r"(x2), "r"(x3)
		     : "memory", "cc");
	return (long)x0;
}

static long receive(char *p, long n)
{
	return call(63, 0, (unsigned long)p, n, 0);
}

static int recovery(void)
{
	/* Flush the diagnostic state before handing the recovery target to PON. */
	call(81, 0, 0, 0, 0); /* sync(2) */
	call(142, 0xfee1dead, 672274793, 0xa1b2c3d4,
	     (unsigned long)"recovery");
	return 2;
}
#endif

static int listen_for_request(void)
{
	static const char request[] = "RMX1931-RETURN-TO-RECOVERY\n";
	char buf[64];
	unsigned int pos = 0;
	long n, i;

	while ((n = receive(buf, sizeof(buf))) > 0) {
		for (i = 0; i < n; i++) {
			if (pos < sizeof(request) - 1 && buf[i] == request[pos]) {
				if (++pos == sizeof(request) - 1)
					return recovery();
			} else {
				pos = buf[i] == '\n' ? 0 : sizeof(request);
			}
		}
	}
	return 1;
}

#ifdef HOST_TEST
int main(void) { return listen_for_request(); }
#else
void _start(void)
{
	struct {
		unsigned int input, output, control, local;
		unsigned char line, cc[19];
	} t;

	if (!call(29, 0, 0x5401, (unsigned long)&t, 0)) {
		t.input = t.local = 0;
		t.cc[6] = 1;
		t.cc[5] = 0;
		if (call(29, 0, 0x5402, (unsigned long)&t, 0))
			call(93, 3, 0, 0, 0);
	}
	call(93, listen_for_request(), 0, 0, 0);
	__builtin_unreachable();
}
#endif
