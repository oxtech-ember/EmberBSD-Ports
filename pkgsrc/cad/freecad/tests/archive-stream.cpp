// SPDX-License-Identifier: LGPL-2.1-or-later
// Origin: EmberBSD contributors (AI-assisted).
// Set SRC to the FreeCAD source root and use the SDK compiler and libraries.
// "$CXX" -std=c++23 -Ifiles -I"$SRC/src" tests/archive-stream.cpp files/Archive.cpp -larchive -lz -o test-archive
// Pass a new archive path in an empty work directory.
#include "ArchiveStream.h"

#include <clocale>
#include <fstream>
#include <iterator>
#include <limits>
#include <random>
#include <stdexcept>
#include <sstream>
#include <zlib.h>
#include <string>

int main(int argc, char** argv)
{
    if (argc != 2) return 2;
    std::setlocale(LC_CTYPE, "");
    const std::string path = argv[1];
    const std::string first = "FreeCAD document payload\n";
    const std::string utf8 = "mesh/модель-三.3mf";
    std::string payload(2 * 1024 * 1024, '\0');
    std::mt19937 generator(0x51a7u);
    for (char& value : payload) value = static_cast<char>(generator() & 0xff);
    {
        std::ofstream expected(path + ".payload", std::ios::binary);
        expected.write(payload.data(), static_cast<std::streamsize>(payload.size()));
        if (!expected) return 12;
    }
    {
        Base::ArchiveOutputStream output(path);
        output.setLevel(6);
        output.putNextEntry("Document.xml");
        output.write(first.data(), first.size());
        output.putNextEntry(utf8);
        output.write(payload.data(), payload.size());
        output.putNextEntry("GuiDocument.xml");
        output << "<GuiDocument/>";
        output.finish();
    }
    {
        // XMLReader consumes the first entry directly. readFiles then advances.
        Base::ArchiveInputStream xml(path);
        std::string content((std::istreambuf_iterator<char>(xml)), {});
        if (content != first) return 33;
        const auto* extra = xml.getNextEntry();
        if (!extra || extra->name != utf8) return 34;
        if (std::string(std::istreambuf_iterator<char>(xml), {}) != payload) return 35;
        if (!xml.getNextEntry()) return 36;
        if (xml.getNextEntry() || xml.peek() != std::char_traits<char>::eof()) return 37;
    }
    {
        Base::ArchiveInputStream input(path);
        auto entry = input.getNextEntry();
        if (!entry || entry->name != "Document.xml") return 3;
        std::string content((std::istreambuf_iterator<char>(input)), {});
        if (content != first) return 4;
        entry = input.getNextEntry();
        if (!entry || entry->name != utf8) return 5;
        content.assign(std::istreambuf_iterator<char>(input), {});
        if (content != payload) return 6;
        entry = input.getNextEntry();
        if (!entry || entry->name != "GuiDocument.xml") return 7;
        content.assign(std::istreambuf_iterator<char>(input), {});
        if (content != "<GuiDocument/>") return 8;
        if (input.getNextEntry()) return 9;
    }
    {
        std::ifstream file(path, std::ios::binary);
        std::string archiveBytes((std::istreambuf_iterator<char>(file)), {});
        std::stringstream embedded(std::string("prefix-data:") + archiveBytes + "suffix-data:");
        embedded.seekg(12);
        Base::ArchiveFile archive(embedded);
        auto embeddedMesh = archive.open(utf8);
        std::string embeddedContent((std::istreambuf_iterator<char>(*embeddedMesh)), {});
        if (embeddedContent != payload) return 16;
    }
    {
        std::ifstream file(path, std::ios::binary);
        Base::ArchiveFile archive(file);
        auto mesh = archive.open(utf8);
        std::string content((std::istreambuf_iterator<char>(*mesh)), {});
        if (content != payload) return 14;
        auto document = archive.open("Document.xml");
        content.assign(std::istreambuf_iterator<char>(*document), {});
        if (content != first) return 15;
    }
    {
        std::ifstream file(path, std::ios::binary);
        std::string bytes((std::istreambuf_iterator<char>(file)), {});
        if (bytes.size() < 16) return 10;
        bytes.resize(bytes.size() / 2);
        const std::string broken = path + ".truncated";
        std::ofstream out(broken, std::ios::binary);
        out.write(bytes.data(), static_cast<std::streamsize>(bytes.size()));
        out.close();
        bool failed = false;
        try {
            Base::ArchiveInputStream input(broken);
            while (auto entry = input.getNextEntry()) {
                (void)entry;
                input.ignore(std::numeric_limits<std::streamsize>::max());
            }
            failed = input.bad();
        }
        catch (const std::exception&) { failed = true; }
        if (!failed) return 11;
    }
    {
        std::ostringstream compressed(std::ios::binary);
        Base::GzipOutputStream gzip(compressed);
        gzip.write(payload.data(), static_cast<std::streamsize>(payload.size()));
        gzip.finish();
        const std::string bytes = compressed.str();
        z_stream stream{};
        if (inflateInit2(&stream, MAX_WBITS + 16) != Z_OK) return 17;
        std::string restored(payload.size(), '\0');
        stream.next_in = reinterpret_cast<Bytef*>(const_cast<char*>(bytes.data()));
        stream.avail_in = static_cast<uInt>(bytes.size());
        stream.next_out = reinterpret_cast<Bytef*>(restored.data());
        stream.avail_out = static_cast<uInt>(restored.size());
        const int result = inflate(&stream, Z_FINISH);
        inflateEnd(&stream);
        if (result != Z_STREAM_END || restored != payload) return 18;
    }
    class FailedOutputBuffer final : public std::streambuf {
    protected:
        std::streamsize xsputn(const char*, std::streamsize) override { return 0; }
        int_type overflow(int_type) override { return traits_type::eof(); }
    } failedBuffer;
    std::ostream failedOutput(&failedBuffer);
    for (int level : {-1, 0, 1, 9}) {
        std::ostringstream sink;
        Base::ArchiveOutputStream output(sink);
        output.setLevel(level);
        output.putNextEntry("Document.xml");
        output << first;
        output.finish();
        std::istringstream source(sink.str());
        Base::ArchiveInputStream input(source);
        const auto* entry = input.getNextEntry();
        if (!entry || entry->name != "Document.xml") return 31;
        std::string result((std::istreambuf_iterator<char>(input)), {});
        if (result != first) return 32;
    }
    bool writeFailed = false;
    try {
        Base::ArchiveOutputStream output(failedOutput);
        output.putNextEntry("broken");
        output << "data";
        output.finish();
    }
    catch (const std::exception&) { writeFailed = true; }
    if (!writeFailed) return 13;
    return 0;
}
