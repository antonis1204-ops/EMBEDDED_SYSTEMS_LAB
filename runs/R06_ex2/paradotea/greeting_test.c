#include <stdio.h>
#include <unistd.h>
#include <sys/syscall.h>

#define SYS_greeting 386

int main(void)
{
    long ret;

    ret = syscall(SYS_greeting);
    if (ret < 0) {
        perror("greeting");
        return 1;
    }
    printf("System call %d returned %ld\n", SYS_greeting, ret);
    return 0;
}
