import os
import json
from concurrent.futures import ThreadPoolExecutor
import threading
from time import sleep


class DirectoryParser:
    
    def __init__(self, directory_path, parse_function, max_threads=5):
        self.directory_path = directory_path
        self.parse_function = parse_function
        self.max_threads = max_threads
        self.thread_pool = ThreadPoolExecutor(max_workers=max_threads)
        self.stop_event = threading.Event()
        self.is_parsing = False


    def parse(self, parse_args ):
        self.is_parsing = True
        parsed_files = []
        
        if os.path.exists('parsed_files.json'):
            with open('parsed_files.json', 'r', encoding='utf8') as f:
                parsed_files = json.load(f)

        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            for root, dirs, files in os.walk(self.directory_path):
                for file in files:
                    file_path = os.path.join(root, file)

                    if file_path not in parsed_files:
                        while self.stop_event.is_set():
                            sleep(1)
                        executor.submit(self.parse_file, file_path, parse_args, parsed_files)

        with open('parsed_files.json', 'w', encoding='utf8') as f:
            json.dump(parsed_files, f)

    def stop(self):
        self.stop_event.set()
        self.is_parsing = False
        threading.Thread(target=self.thread_pool.shutdown).start()

    def continue_parsing(self):
        self.stop_event.clear()
        self.is_parsing = True



    def parse_file(self, file_path, parse_args, parsed_files):
        with open(file_path, 'r') as f:
            content = f.read()
            self.parse_function(content, parse_args)

            parsed_files.append(file_path)

            with open('parsed_files.json', 'w',encoding='utf8') as f:
                json.dump(parsed_files, f)



    def get_parsed_files(self):
        if os.path.exists('parsed_files.json'):
            with open('parsed_files.json', 'r') as f:
                return json.load(f)
        else:
            return []
        
    def get_unparsed_files(self):
        parsed_files = self.get_parsed_files()
        all_files = []
        
        for root, dirs, files in os.walk(self.directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                all_files.append(file_path)
        
        return list(set(all_files) - set(parsed_files))
    
    def get_parsed_files_count(self):
        return len(self.get_parsed_files())
    
    def get_unparsed_files_count(self):
        return len(self.get_unparsed_files())
    
    def get_total_files_count(self):
        return self.get_parsed_files_count() + self.get_unparsed_files_count()
    
