# JobStorage: Saves or merges job data to JSON
import json
import os

class JobStorage:
    def save(self, data:list, filename:str):
        try:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

        except Exception as e:
            print(f"Error saving data: {e}")
    
    def merge(self, new_data:list, filename:str) -> list:
        if not os.path.exists(filename):
            return new_data

        try:
            with open(filename, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
                combined_data = existing_data.copy()

                for item in new_data:
                    if item not in existing_data:
                        combined_data.append(item)
                return combined_data

        except Exception as error:
            print(f"Error reading existing file: {error}")
            return new_data

    def save_and_merge(self, new_data:list, filename:str):
        combined_data = self.merge(new_data, filename)
        self.save(combined_data, filename)