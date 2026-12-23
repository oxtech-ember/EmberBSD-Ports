// SPDX-License-Identifier: LGPL-2.1-or-later
// Origin: EmberBSD contributors (AI-assisted).
#include "ArchiveStream.h"

#include <archive.h>
#include <archive_entry.h>
#include <zlib.h>

#include <algorithm>
#include <array>
#include <cstring>
#include <fstream>
#include <stdexcept>

namespace Base {
namespace {
constexpr std::size_t bufferSize = 32768;

void check(int result, archive* handle, const char* operation)
{
    if (result < ARCHIVE_OK) {
        const char* detail = archive_error_string(handle);
        throw std::ios_base::failure(std::string(operation) + ": " + (detail ? detail : "archive error"));
    }
}

struct ReadClient {
    std::istream* input;
    std::streampos base;
};

int readOpen(archive*, void*) { return ARCHIVE_OK; }
la_int64_t readSeek(archive*, void* client, la_int64_t offset, int whence)
{
    auto* source = static_cast<ReadClient*>(client);
    auto& input = *source->input;
    input.clear();
    std::streamoff relative;
    if (whence == SEEK_SET) {
        relative = static_cast<std::streamoff>(offset);
        input.seekg(source->base + relative);
    }
    else if (whence == SEEK_CUR) {
        const auto current = input.tellg();
        if (current == std::streampos(-1)) return -1;
        relative = static_cast<std::streamoff>(current - source->base) + static_cast<std::streamoff>(offset);
        input.seekg(source->base + relative);
    }
    else if (whence == SEEK_END) {
        input.seekg(0, std::ios::end);
        const auto end = input.tellg();
        if (end == std::streampos(-1)) return -1;
        relative = static_cast<std::streamoff>(end - source->base) + static_cast<std::streamoff>(offset);
        input.seekg(source->base + relative);
    }
    else {
        return -1;
    }
    if (!input || relative < 0) return -1;
    return static_cast<la_int64_t>(relative);
}
la_ssize_t readBlock(archive*, void* client, const void** block)
{
    auto* input = static_cast<ReadClient*>(client)->input;
    static thread_local std::array<char, bufferSize> data;
    input->read(data.data(), static_cast<std::streamsize>(data.size()));
    const auto count = input->gcount();
    *block = data.data();
    if (count == 0 && input->bad()) return -1;
    return count > 0 ? static_cast<la_ssize_t>(count) : 0;
}
int readClose(archive*, void*) { return ARCHIVE_OK; }

int writeOpen(archive*, void*) { return ARCHIVE_OK; }
la_ssize_t writeBlock(archive*, void* client, const void* data, size_t size)
{
    auto* output = static_cast<std::ostream*>(client);
    output->write(static_cast<const char*>(data), static_cast<std::streamsize>(size));
    return *output ? static_cast<la_ssize_t>(size) : -1;
}
int writeClose(archive*, void* client)
{
    auto* output = static_cast<std::ostream*>(client);
    output->flush();
    return *output ? ARCHIVE_OK : ARCHIVE_FATAL;
}
}

class ArchiveInputStream::Buffer final : public std::streambuf {
public:
    explicit Buffer(std::istream& source, std::streampos start = std::streampos(-1)) : input(&source), handle(archive_read_new())
    {
        if (start == std::streampos(-1)) start = input->tellg();
        if (start == std::streampos(-1)) throw std::ios_base::failure("archive source must support seeking");
        client = {input, start};
        input->clear(); input->seekg(start);
        archive_read_support_format_zip(handle);
        archive_read_support_filter_all(handle);
        archive_read_set_seek_callback(handle, readSeek);
        check(archive_read_open(handle, &client, readOpen, readBlock, readClose), handle, "open archive");
        setg(data.data(), data.data(), data.data());
    }
    explicit Buffer(const std::string& path) : file(path, std::ios::binary), input(&file), handle(archive_read_new())
    {
        if (!file) throw std::ios_base::failure("open archive file: " + path);
        archive_read_support_format_zip(handle);
        archive_read_support_filter_all(handle);
        client = {input, std::streampos(0)};
        archive_read_set_seek_callback(handle, readSeek);
        check(archive_read_open(handle, &client, readOpen, readBlock, readClose), handle, "open archive");
        setg(data.data(), data.data(), data.data());
    }
    ~Buffer() override { if (handle) archive_read_free(handle); }
    const ArchiveEntry* next()
    {
        setg(data.data(), data.data(), data.data());
        if (state == State::End) return nullptr;
        if (state == State::Entry)
            check(archive_read_data_skip(handle), handle, "skip archive entry");
        state = State::End;
        archive_entry* entry = nullptr;
        const int result = archive_read_next_header(handle, &entry);
        if (result == ARCHIVE_EOF) { item = {}; return nullptr; }
        check(result, handle, "read archive header");
        const char* name = archive_entry_pathname_utf8(entry);
        if (!name) name = archive_entry_pathname(entry);
        if (!name) throw std::ios_base::failure("missing ZIP entry name");
        item.name = name;
        item.size = archive_entry_size(entry);
        item.directory = archive_entry_filetype(entry) == AE_IFDIR;
        item.valid = true;
        state = State::Entry;
        return &item;
    }
protected:
    int_type underflow() override
    {
        // XMLReader reads the first file directly. Other callers iterate by name.
        if (state == State::Initial) next();
        if (state != State::Entry) return traits_type::eof();
        const la_ssize_t count = archive_read_data(handle, data.data(), data.size());
        if (count < 0) throw std::ios_base::failure("read archive entry");
        if (count == 0) return traits_type::eof();
        setg(data.data(), data.data(), data.data() + count);
        return traits_type::to_int_type(*gptr());
    }
private:
    std::ifstream file;
    std::istream* input;
    ReadClient client{};
    archive* handle;
    std::array<char, bufferSize> data{};
    ArchiveEntry item;
    enum class State { Initial, Entry, End };
    State state {State::Initial};
};

ArchiveInputStream::ArchiveInputStream(const std::string& path) : std::istream(nullptr), buffer(std::make_unique<Buffer>(path)) { rdbuf(buffer.get()); }
ArchiveInputStream::ArchiveInputStream(std::istream& input) : std::istream(nullptr), buffer(std::make_unique<Buffer>(input)) { rdbuf(buffer.get()); }
ArchiveInputStream::ArchiveInputStream(std::istream& input, std::streampos start) : std::istream(nullptr), buffer(std::make_unique<Buffer>(input, start)) { rdbuf(buffer.get()); }
ArchiveInputStream::~ArchiveInputStream() = default;
const ArchiveEntry* ArchiveInputStream::getNextEntry() { clear(); return buffer->next(); }

class ArchiveOutputStream::Buffer final : public std::streambuf {
public:
    explicit Buffer(std::ostream& target) : output(&target) {}
    explicit Buffer(const std::string& path) : file(path, std::ios::binary | std::ios::trunc), output(&file)
    {
        if (!file) throw std::ios_base::failure("create archive file: " + path);
    }
    ~Buffer() override { try { finish(); } catch (...) {} if (handle) archive_write_free(handle); }
    void next(const std::string& name)
    {
        if (finished) throw std::ios_base::failure("archive already closed");
        open();
        finishEntry();
        archive_entry* entry = archive_entry_new();
        if (!entry) throw std::bad_alloc();
        archive_entry_set_pathname(entry, name.c_str());
        const bool directory = !name.empty() && name.back() == '/';
        archive_entry_set_filetype(entry, directory ? AE_IFDIR : AE_IFREG);
        archive_entry_set_perm(entry, 0644);
        if (directory) archive_entry_set_size(entry, 0);
        else archive_entry_unset_size(entry);
        const int status = archive_write_header(handle, entry);
        archive_entry_free(entry);
        check(status, handle, "write archive header");
        active = true;
    }
    void level(int value)
    {
        if (handle) throw std::ios_base::failure("compression already selected");
        if (value < -1 || value > 9) throw std::invalid_argument("invalid ZIP compression level");
        compression = value;
    }
    void finishEntry()
    {
        if (active) { check(archive_write_finish_entry(handle), handle, "finish archive entry"); active = false; }
    }
    void finish()
    {
        if (finished) return;
        open();
        finishEntry();
        check(archive_write_close(handle), handle, "close archive");
        finished = true;
        if (file.is_open()) file.close();
        if (!*output) throw std::ios_base::failure("write archive output");
    }
protected:
    int_type overflow(int_type ch) override
    {
        if (traits_type::eq_int_type(ch, traits_type::eof())) return traits_type::not_eof(ch);
        if (!active) return traits_type::eof();
        const char value = traits_type::to_char_type(ch);
        return archive_write_data(handle, &value, 1) == 1 ? ch : traits_type::eof();
    }
    std::streamsize xsputn(const char* data, std::streamsize count) override
    {
        if (!active) return 0;
        const la_ssize_t result = archive_write_data(handle, data, static_cast<size_t>(count));
        return result < 0 ? 0 : static_cast<std::streamsize>(result);
    }
    int sync() override { return output->good() ? 0 : -1; }
private:
    // libarchive only accepts ZIP options before opening the output stream.
    void open()
    {
        if (handle) return;
        std::unique_ptr<archive, decltype(&archive_write_free)> writer(
            archive_write_new(), &archive_write_free);
        if (!writer) throw std::bad_alloc();
        auto* a = writer.get();
        check(archive_write_set_format_zip(a), a, "select ZIP format");
        if (compression >= 0) {
            const std::string value = std::to_string(compression);
            check(archive_write_set_format_option(a, "zip", "compression-level", value.c_str()),
                  a, "set archive compression");
        }
        check(archive_write_open(a, output, writeOpen, writeBlock, writeClose), a, "open output archive");
        handle = writer.release();
    }

    std::ofstream file;
    std::ostream* output;
    archive* handle {nullptr};
    int compression {-1};
    bool active {false};
    bool finished {false};
};

ArchiveOutputStream::ArchiveOutputStream(const std::string& path) : std::ostream(nullptr), buffer(std::make_unique<Buffer>(path)) { rdbuf(buffer.get()); }
ArchiveOutputStream::ArchiveOutputStream(std::ostream& output) : std::ostream(nullptr), buffer(std::make_unique<Buffer>(output)) { rdbuf(buffer.get()); }
ArchiveOutputStream::~ArchiveOutputStream() = default;
void ArchiveOutputStream::putNextEntry(const std::string& name) { flush(); if (!*this) throw std::ios_base::failure("write archive entry"); buffer->next(name); clear(); }
void ArchiveOutputStream::setLevel(int level) { buffer->level(level); }
void ArchiveOutputStream::finishEntry() { flush(); if (!*this) throw std::ios_base::failure("write archive entry"); buffer->finishEntry(); }
void ArchiveOutputStream::finish() { flush(); if (!*this) throw std::ios_base::failure("write archive"); buffer->finish(); }

ArchiveFile::ArchiveFile(const std::string& value) : path(value) {}
ArchiveFile::ArchiveFile(std::istream& input) : source(&input), start(input.tellg())
{
    if (start == std::streampos(-1)) throw std::ios_base::failure("archive source must support seeking");
}
bool ArchiveFile::isValid() const { try { return !entries().empty(); } catch (...) { return false; } }
bool ArchiveFile::contains(const std::string& name) const { try { for (const auto& entry : entries()) if (entry->name == name) return true; } catch (...) {} return false; }
namespace {
class EntryStream final : public std::istream {
public:
    EntryStream(const std::string& path, const std::string& name) : std::istream(nullptr), input(std::make_unique<ArchiveInputStream>(path))
    {
        find(name);
    }
    EntryStream(std::istream& source, std::streampos start, const std::string& name) : std::istream(nullptr), input(std::make_unique<ArchiveInputStream>(source, start))
    {
        find(name);
    }
private:
    void find(const std::string& name)
    {
        for (auto entry = input->getNextEntry(); entry; entry = input->getNextEntry()) {
            if (entry->name == name) { rdbuf(input->rdbuf()); return; }
        }
        throw std::ios_base::failure("archive entry not found: " + name);
    }
    std::unique_ptr<ArchiveInputStream> input;
};
}
std::unique_ptr<std::istream> ArchiveFile::open(const std::string& name) const
{
    if (source) return std::make_unique<EntryStream>(*source, start, name);
    return std::make_unique<EntryStream>(path, name);
}
std::shared_ptr<const ArchiveFile::Entry> ArchiveFile::find(const std::string& name) const
{
    for (const auto& item : entries()) if (item->name == name) return item;
    return {};
}
std::vector<std::shared_ptr<const ArchiveFile::Entry>> ArchiveFile::entries() const
{
    std::unique_ptr<std::ifstream> owned;
    std::istream* inputStream = source;
    if (!inputStream) {
        owned = std::make_unique<std::ifstream>(path, std::ios::binary);
        if (!*owned) throw std::ios_base::failure("open archive: " + path);
        inputStream = owned.get();
    }
    ArchiveInputStream input(*inputStream, start);
    std::vector<std::shared_ptr<const Entry>> result;
    for (auto item = input.getNextEntry(); item; item = input.getNextEntry()) result.push_back(std::make_shared<Entry>(Entry{item->name, item->size, item->directory}));
    return result;
}
std::unique_ptr<std::istream> ArchiveFile::open(const std::shared_ptr<const Entry>& entry) const
{
    if (!entry) throw std::invalid_argument("invalid archive entry");
    return open(entry->name);
}

class GzipOutputStream::Buffer final : public std::streambuf {
public:
    explicit Buffer(std::ostream& target) : output(target) { std::memset(&stream, 0, sizeof(stream)); if (deflateInit2(&stream, Z_DEFAULT_COMPRESSION, Z_DEFLATED, MAX_WBITS + 16, 8, Z_DEFAULT_STRATEGY) != Z_OK) throw std::runtime_error("gzip initialization failed"); }
    ~Buffer() override { try { finish(); } catch (...) {} deflateEnd(&stream); }
    void finish()
    {
        if (done) return;
        std::array<unsigned char, bufferSize> out{};
        int result;
        do { stream.next_in = nullptr; stream.avail_in = 0; stream.next_out = out.data(); stream.avail_out = out.size(); result = deflate(&stream, Z_FINISH); output.write(reinterpret_cast<char*>(out.data()), out.size() - stream.avail_out); } while (result == Z_OK);
        if (result != Z_STREAM_END || !output) throw std::ios_base::failure("finish gzip stream");
        done = true;
    }
protected:
    int_type overflow(int_type c) override { if (traits_type::eq_int_type(c, traits_type::eof())) return traits_type::not_eof(c); char value = traits_type::to_char_type(c); return xsputn(&value, 1) == 1 ? c : traits_type::eof(); }
    std::streamsize xsputn(const char* data, std::streamsize count) override
    {
        if (done) return 0;
        if (count <= 0) return count;
        std::array<unsigned char, bufferSize> out{};
        std::streamsize consumed = 0;
        constexpr std::streamsize inputChunk = 64 * 1024;
        while (consumed < count) {
            const auto chunk = static_cast<uInt>(std::min(inputChunk, count - consumed));
            stream.next_in = reinterpret_cast<Bytef*>(const_cast<char*>(data + consumed));
            stream.avail_in = chunk;
            while (stream.avail_in) {
                stream.next_out = out.data(); stream.avail_out = out.size();
                if (deflate(&stream, Z_NO_FLUSH) != Z_OK) return consumed;
                output.write(reinterpret_cast<char*>(out.data()), out.size() - stream.avail_out);
                if (!output) return consumed;
            }
            consumed += chunk;
        }
        return consumed;
    }
    int sync() override { output.flush(); return output ? 0 : -1; }
private:
    std::ostream& output; z_stream stream{}; bool done {false};
};
GzipOutputStream::GzipOutputStream(std::ostream& output) : std::ostream(nullptr), buffer(std::make_unique<Buffer>(output)) { rdbuf(buffer.get()); }
GzipOutputStream::~GzipOutputStream() = default;
void GzipOutputStream::finish() { flush(); if (!*this) throw std::ios_base::failure("write gzip stream"); buffer->finish(); }

} // namespace Base
