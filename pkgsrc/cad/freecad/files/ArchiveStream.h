// SPDX-License-Identifier: LGPL-2.1-or-later
// Origin: EmberBSD contributors (AI-assisted).
#pragma once

#include <ios>
#include <istream>
#include <memory>
#include <ostream>
#include <string>
#include <streambuf>
#include <vector>

#include <FCGlobal.h>

struct archive;

namespace Base {

struct ArchiveEntry {
    std::string name;
    long long size {0};
    bool directory {false};
    bool valid {false};
    bool isValid() const { return valid; }
    const std::string& getName() const { return name; }
    long long getSize() const { return size; }
    bool isDirectory() const { return directory; }
    std::string toString() const { return name; }
};

class BaseExport ArchiveInputStream : public std::istream {
public:
    explicit ArchiveInputStream(const std::string& path);
    explicit ArchiveInputStream(std::istream& input);
    ArchiveInputStream(std::istream& input, std::streampos start);
    ~ArchiveInputStream() override;
    ArchiveInputStream(const ArchiveInputStream&) = delete;
    ArchiveInputStream& operator=(const ArchiveInputStream&) = delete;
    const ArchiveEntry* getNextEntry();
private:
    class Buffer;
    std::unique_ptr<Buffer> buffer;
};

class BaseExport ArchiveOutputStream : public std::ostream {
public:
    explicit ArchiveOutputStream(const std::string& path);
    explicit ArchiveOutputStream(std::ostream& output);
    ~ArchiveOutputStream() override;
    ArchiveOutputStream(const ArchiveOutputStream&) = delete;
    ArchiveOutputStream& operator=(const ArchiveOutputStream&) = delete;
    void putNextEntry(const std::string& name);
    void setLevel(int level);
    void finishEntry();
    void finish();
private:
    class Buffer;
    std::unique_ptr<Buffer> buffer;
};

class BaseExport ArchiveFile {
public:
    struct Entry { std::string name; long long size {0}; bool directory {false}; const std::string& getName() const { return name; } long long getSize() const { return size; } bool isValid() const { return true; } };
    explicit ArchiveFile(const std::string& path);
    explicit ArchiveFile(std::istream& input);
    bool isValid() const;
    bool contains(const std::string& name) const;
    std::unique_ptr<std::istream> open(const std::string& name) const;
    std::shared_ptr<const Entry> find(const std::string& name) const;
    std::vector<std::shared_ptr<const Entry>> entries() const;
    std::unique_ptr<std::istream> open(const std::shared_ptr<const Entry>& entry) const;
private:
    std::string path;
    std::istream* source {nullptr};
    std::streampos start {std::streampos(-1)};
};

class BaseExport GzipOutputStream : public std::ostream {
public:
    explicit GzipOutputStream(std::ostream& output);
    ~GzipOutputStream() override;
    void finish();
private:
    class Buffer;
    std::unique_ptr<Buffer> buffer;
};

} // namespace Base
