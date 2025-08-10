import os
import sys
import time
import concurrent.futures
from multiprocessing import Manager, Process, Queue

def process_files_buffered(file_list, keywords, buffer_size=8192):
    """
    Обробка файлів з буферизацією для роботи з великими файлами
    """
    results = {}
    for file_path in file_list:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Буферизоване читання файлу частинами
                content = ""
                while True:
                    buffer = f.read(buffer_size)
                    if not buffer:
                        break
                    content += buffer
                    
            for keyword in keywords:
                if keyword in content:
                    results.setdefault(keyword, []).append(file_path)
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")
    return results

def process_files(file_list, keywords):
    """
    Оригінальна функція обробки файлів (залишається для порівняння)
    """
    results = {}
    for file_path in file_list:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            for keyword in keywords:
                if keyword in content:
                    results.setdefault(keyword, []).append(file_path)
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")
    return results

def search_threading_buffered(files, keywords, num_threads=4, buffer_size=8192):
    """
    Threading версія з буферизацією
    """
    chunk_size = (len(files) + num_threads - 1) // num_threads
    chunks = [files[i:i+chunk_size] for i in range(0, len(files), chunk_size)]
    results = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(process_files_buffered, chunk, keywords, buffer_size) for chunk in chunks]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    
    final_result = {}
    for res in results:
        for keyword, file_list in res.items():
            final_result.setdefault(keyword, []).extend(file_list)
    return final_result

def search_threading(files, keywords, num_threads=4):
    chunk_size = (len(files) + num_threads - 1) // num_threads
    chunks = [files[i:i+chunk_size] for i in range(0, len(files), chunk_size)]
    results = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(process_files, chunk, keywords) for chunk in chunks]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    
    final_result = {}
    for res in results:
        for keyword, file_list in res.items():
            final_result.setdefault(keyword, []).extend(file_list)
    return final_result

def worker_process_buffered(file_queue, keywords, result_queue, buffer_size=8192):
    """
    Worker процес з буферизацією для multiprocessing
    """
    local_results = {}
    while not file_queue.empty():
        try:
            file_path = file_queue.get_nowait()
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    # Буферизоване читання файлу частинами
                    content = ""
                    while True:
                        buffer = f.read(buffer_size)
                        if not buffer:
                            break
                        content += buffer
                        
                for keyword in keywords:
                    if keyword in content:
                        local_results.setdefault(keyword, []).append(file_path)
            except Exception as e:
                print(f"Error processing {file_path}: {str(e)}")
        except Exception:
            break
    result_queue.put(local_results)

def worker_process(file_queue, keywords, result_queue):
    local_results = {}
    while not file_queue.empty():
        try:
            file_path = file_queue.get_nowait()
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                for keyword in keywords:
                    if keyword in content:
                        local_results.setdefault(keyword, []).append(file_path)
            except Exception as e:
                print(f"Error processing {file_path}: {str(e)}")
        except Exception:
            break
    result_queue.put(local_results)

def search_multiprocessing_buffered(files, keywords, num_processes=4, buffer_size=8192):
    """
    Multiprocessing версія з буферизацією
    """
    manager = Manager()
    file_queue = manager.Queue()
    result_queue = manager.Queue()
    
    for file_path in files:
        file_queue.put(file_path)
    
    processes = []
    for _ in range(num_processes):
        p = Process(target=worker_process_buffered, args=(file_queue, keywords, result_queue, buffer_size))
        p.start()
        processes.append(p)
    
    for p in processes:
        p.join()
    
    final_result = {}
    while not result_queue.empty():
        res = result_queue.get()
        for keyword, file_list in res.items():
            final_result.setdefault(keyword, []).extend(file_list)
    return final_result

def search_multiprocessing(files, keywords, num_processes=4):
    manager = Manager()
    file_queue = manager.Queue()
    result_queue = manager.Queue()
    
    for file_path in files:
        file_queue.put(file_path)
    
    processes = []
    for _ in range(num_processes):
        p = Process(target=worker_process, args=(file_queue, keywords, result_queue))
        p.start()
        processes.append(p)
    
    for p in processes:
        p.join()
    
    final_result = {}
    while not result_queue.empty():
        res = result_queue.get()
        for keyword, file_list in res.items():
            final_result.setdefault(keyword, []).extend(file_list)
    return final_result

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python file_searcher.py <file_path>")
        print("Note: Keywords are now hardcoded in the script")
        sys.exit(1)
    
    file_path = sys.argv[1]
    # Змінюємо ключові слова на нові
    keywords = ['algorithm', 'database', 'network', 'security', 'programming', 'python', 'javascript', 'artificial intelligence']
    
    if not os.path.isfile(file_path):
        print(f"Error: {file_path} is not a valid file")
        sys.exit(1)
    
    files = [file_path]
    
    print(f"Searching in file: {file_path}")
    print(f"Searching for keywords: {', '.join(keywords)}")
    
    # Оригінальна threading версія
    start_time = time.time()
    results_threading = search_threading(files, keywords)
    threading_time = time.time() - start_time
    print(f"\nOriginal Threading results (time: {threading_time:.4f}s):")
    for keyword, paths in results_threading.items():
        print(f"  {keyword}: found in {len(paths)} files")
    
    # Буферизована threading версія
    start_time = time.time()
    results_threading_buffered = search_threading_buffered(files, keywords)
    threading_buffered_time = time.time() - start_time
    print(f"\nBuffered Threading results (time: {threading_buffered_time:.4f}s):")
    for keyword, paths in results_threading_buffered.items():
        print(f"  {keyword}: found in {len(paths)} files")
    
    # Оригінальна multiprocessing версія
    start_time = time.time()
    results_multiprocessing = search_multiprocessing(files, keywords)
    multiprocessing_time = time.time() - start_time
    print(f"\nOriginal Multiprocessing results (time: {multiprocessing_time:.4f}s):")
    for keyword, paths in results_multiprocessing.items():
        print(f"  {keyword}: found in {len(paths)} files")
    
    # Буферизована multiprocessing версія
    start_time = time.time()
    results_multiprocessing_buffered = search_multiprocessing_buffered(files, keywords)
    multiprocessing_buffered_time = time.time() - start_time
    print(f"\nBuffered Multiprocessing results (time: {multiprocessing_buffered_time:.4f}s):")
    for keyword, paths in results_multiprocessing_buffered.items():
        print(f"  {keyword}: found in {len(paths)} files")
    
    # Порівняння результатів
    print(f"\n{'='*50}")
    print("PERFORMANCE COMPARISON:")
    print(f"Original Threading:     {threading_time:.4f}s")
    print(f"Buffered Threading:     {threading_buffered_time:.4f}s")
    print(f"Original Multiprocessing: {multiprocessing_time:.4f}s")
    print(f"Buffered Multiprocessing: {multiprocessing_buffered_time:.4f}s")
    
    # Валідація результатів
    threading_sorted = {k: sorted(v) for k, v in results_threading.items()}
    threading_buffered_sorted = {k: sorted(v) for k, v in results_threading_buffered.items()}
    multiprocessing_sorted = {k: sorted(v) for k, v in results_multiprocessing.items()}
    multiprocessing_buffered_sorted = {k: sorted(v) for k, v in results_multiprocessing_buffered.items()}
    
    print(f"\nValidation:")
    print(f"Original vs Buffered Threading: {'✓ Match' if threading_sorted == threading_buffered_sorted else '✗ Different'}")
    print(f"Original vs Buffered Multiprocessing: {'✓ Match' if multiprocessing_sorted == multiprocessing_buffered_sorted else '✗ Different'}")
    print(f"Threading vs Multiprocessing: {'✓ Match' if threading_sorted == multiprocessing_sorted else '✗ Different'}")