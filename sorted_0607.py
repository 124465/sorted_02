import os
import sys
import heapq
import shutil
import tempfile
from multiprocessing import Pool, cpu_count


def read_numbers(f, limit):
    nums = []

    while len(nums) < limit:
        line = f.readline()

        if not line:
            break

        line = line.strip()

        if line:
            nums.append(int(line))

    return nums


def write_numbers(file_name, nums):
    with open(file_name, "w", encoding="utf-8") as f:
        for x in nums:
            f.write(str(x))
            f.write("\n")


def sort_part(args):
    nums, tmp_dir, idx = args

    nums.sort()

    name = os.path.join(tmp_dir, "part_%05d.txt" % idx)
    write_numbers(name, nums)

    return name


def split_and_sort(source_file, max_numbers):
    folder = os.path.dirname(os.path.abspath(source_file))
    tmp_dir = tempfile.mkdtemp(dir=folder)

    workers = cpu_count()
    parts = []
    tasks = []
    idx = 0

    with open(source_file, "r", encoding="utf-8", errors="ignore") as f:
        while True:
            nums = read_numbers(f, max_numbers)

            if not nums:
                break

            tasks.append((nums, tmp_dir, idx))
            idx += 1

            if len(tasks) == workers:
                with Pool(workers) as pool:
                    parts.extend(pool.map(sort_part, tasks))
                tasks.clear()

    if tasks:
        with Pool(workers) as pool:
            parts.extend(pool.map(sort_part, tasks))

    return parts, tmp_dir


def merge_parts(parts, output_file):
    files = []
    heap = []

    for i, name in enumerate(parts):
        f = open(name, "r", encoding="utf-8")
        files.append(f)

        line = f.readline()
        if line:
            heapq.heappush(heap, (int(line.strip()), i))

    with open(output_file, "w", encoding="utf-8") as out:
        buf = []

        while heap:
            value, file_idx = heapq.heappop(heap)
            buf.append(str(value))

            if len(buf) >= 10000:
                out.write("\n".join(buf))
                out.write("\n")
                buf.clear()

            line = files[file_idx].readline()

            if line:
                heapq.heappush(heap, (int(line.strip()), file_idx))

        if buf:
            out.write("\n".join(buf))
            out.write("\n")

    for f in files:
        f.close()


def external_sort(source_file, max_numbers):
    folder = os.path.dirname(os.path.abspath(source_file))
    base = os.path.basename(source_file)

    output_file = os.path.join(folder, "sorted_" + base)

    parts, tmp_dir = split_and_sort(source_file, max_numbers)

    try:
        merge_parts(parts, output_file)
    finally:
        shutil.rmtree(tmp_dir)

    return output_file


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage:")
        print("python sorted_0607.py random_numbers.txt 1000000")
        sys.exit(1)

    source_file = sys.argv[1]
    max_numbers = int(sys.argv[2])

    result = external_sort(source_file, max_numbers)

    print("Sorted file created:")
    print(result)