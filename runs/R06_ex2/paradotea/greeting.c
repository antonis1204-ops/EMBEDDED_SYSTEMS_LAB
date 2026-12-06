#include <linux/kernel.h>
#include <linux/syscalls.h>

SYSCALL_DEFINE0(greeting)
{
    printk(KERN_INFO "Greeting from kernel and team no %d\n", 20);
    return 0;
}
