#include <filesystem>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> values{"wasi", "noeh"};
    const std::filesystem::path path{values.front()};
    return path == "wasi" && values.size() == 2 ? 0 : 1;
}
