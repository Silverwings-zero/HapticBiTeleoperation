# import h5py

# h5_path = "/home/panda/bc_data/gello/0731_120459/_conv/multiview/train/none/traj_1.h5"

# def print_structure(name, obj):
#     indent = "  " * name.count('/')
#     if isinstance(obj, h5py.Dataset):
#         print(f"{indent}- {name} (Dataset) | shape: {obj.shape}, dtype: {obj.dtype}")
#     elif isinstance(obj, h5py.Group):
#         print(f"{indent}- {name} (Group)")

# with h5py.File(h5_path, "r") as f:
#     print("HDF5 file structure:")
#     f.visititems(print_structure)

#     print("\nSample data (first element if dataset):")
#     def try_print_sample(name, obj):
#         if isinstance(obj, h5py.Dataset):
#             try:
#                 print(f"{name}[0] = {obj[0]}")
#             except Exception as e:
#                 print(f"Could not print {name}[0]: {e}")

#     f.visititems(try_print_sample)
import h5py

h5_path = "/home/panda/bc_data/gello/0801_130224/_conv/multiview/train/none/traj_1.h5"

def print_structure(name, obj):
    indent = "  " * name.count('/')
    if isinstance(obj, h5py.Dataset):
        print(f"{indent}- {name} (Dataset) | shape: {obj.shape}, dtype: {obj.dtype}")
    elif isinstance(obj, h5py.Group):
        print(f"{indent}- {name} (Group)")

with h5py.File(h5_path, "r") as f:
    print("HDF5 file structure:")
    f.visititems(print_structure)

    print("\nSample data (first 10 elements if dataset):")
    def try_print_sample(name, obj):
        if isinstance(obj, h5py.Dataset):
            try:
                length = min(100, obj.shape[0])  # Handle datasets smaller than 10 elements
                print(f"{name}[:{length}] = {obj[:length]}")
            except Exception as e:
                print(f"Could not print {name}[:10]: {e}")

    f.visititems(try_print_sample)
