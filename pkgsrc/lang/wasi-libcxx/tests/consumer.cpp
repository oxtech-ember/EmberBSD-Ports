#include <filesystem>
#include <stdexcept>
#include <string>
#include <vector>

int main() {
    try {
        std::vector<std::string> values{"wasi", "libc++"};
        const std::filesystem::path root{values.front()};
        throw std::runtime_error(root.string());
    } catch (const std::runtime_error &) {
        return 0;
    }
}
