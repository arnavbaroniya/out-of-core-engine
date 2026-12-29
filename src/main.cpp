#include <iostream>
#include <unistd.h>

int main() {
    const long page_size = sysconf(_SC_PAGESIZE);
    std::cout << "ooc engine ready (C++" << __cplusplus
              << ", OS page size" << page_size << "bytes)\n";
    return 0;
}