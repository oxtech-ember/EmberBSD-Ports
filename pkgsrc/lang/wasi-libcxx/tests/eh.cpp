#include <filesystem>
#include <stdexcept>
#include <string>
#include <vector>

int main() {
    try {
        std::vector<std::string> values{"wasi", "eh"};
        const std::filesystem::path path{values.front()};
        throw std::runtime_error(path.string());
    } catch (const std::runtime_error &) {
        return 0;
    }
}
