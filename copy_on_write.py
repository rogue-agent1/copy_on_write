#!/usr/bin/env python3
"""Copy-on-Write — lazy copying data structure (like fork())."""

class COWPage:
    def __init__(self, data=None, size=64):
        self._data = bytearray(data or b'\0' * size); self.refcount = 1

class COWArray:
    def __init__(self, size=256, page_size=64):
        self.page_size = page_size
        self.num_pages = (size + page_size - 1) // page_size
        self.pages = [COWPage(size=page_size) for _ in range(self.num_pages)]
        self.copies = 0
    def fork(self):
        clone = COWArray.__new__(COWArray)
        clone.page_size = self.page_size; clone.num_pages = self.num_pages
        clone.pages = list(self.pages); clone.copies = 0
        for p in clone.pages: p.refcount += 1
        return clone
    def write(self, offset, data):
        for i, b in enumerate(data):
            pi = (offset + i) // self.page_size; po = (offset + i) % self.page_size
            page = self.pages[pi]
            if page.refcount > 1:
                page.refcount -= 1
                self.pages[pi] = COWPage(bytes(page._data)); self.copies += 1
            self.pages[pi]._data[po] = b
    def read(self, offset, length):
        result = bytearray()
        for i in range(length):
            pi = (offset + i) // self.page_size; po = (offset + i) % self.page_size
            result.append(self.pages[pi]._data[po])
        return bytes(result)

if __name__ == "__main__":
    parent = COWArray(256, 64)
    parent.write(0, b"Parent data here")
    child = parent.fork()
    child.write(0, b"Child modified!!")
    print(f"Parent: {parent.read(0, 16)}")
    print(f"Child:  {child.read(0, 16)}")
    print(f"Pages copied on write: {child.copies}")
