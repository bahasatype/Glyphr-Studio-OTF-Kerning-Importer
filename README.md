# OTF to Glyphr Studio 2 Kerning Importer

A simple tool to fix missing kerning in Glyphr Studio 2 projects. It copies the kerning data from your original .otf font file into your .gs2 project file.

## Requirements

1.  Python 3 installed on your computer.
2.  The fonttools library.

## How to Setup

1.  Download this folder.
2.  Open your Terminal (Mac) or Command Prompt (Windows).
3.  Install the required tool by typing this command and pressing Enter:

    ```bash
    pip install fonttools
    ```

## How to Use

1.  Place your .gs2 project file and your .otf font file in this same folder.
2.  Run the script using this pattern:

    ```bash
    python3 import_otf_kerning.py [YourProject.gs2] [YourFont.otf] [NewProject.gs2]
    ```

### Example
If your files are named MyFont.gs2 and MyFont-Regular.otf, you would run:

```bash
python3 import_otf_kerning.py "MyFont.gs2" "MyFont-Regular.otf" "MyFont-Fixed.gs2"
```

3.  Done! Open the new file (MyFont-Fixed.gs2) in Glyphr Studio 2. All your kerning should be there.

---
Note: Make sure to use quotes "" if your filenames have spaces (e.g., "Jean Renoir.gs2").
