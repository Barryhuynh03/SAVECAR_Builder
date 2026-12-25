# Install guide for beginners (Windows)

Never used GitHub before? Follow the pictures. Nothing here needs coding.

You will download two things:

1. **Save Garage**, the GTA VI save editor. You use its `.exe` version.
2. **SAVECAR_builder**, this tool. It lives inside Save Garage's folder.

**Already have the `.exe` version of Save Garage (1.59.0 or later)?** Start at [step 3](#step-3-download-savecar_builder).

> The Windows windows in these pictures are simplified drawings. Yours may look a little different, but the buttons have the same names.

## Step 1: Download Save Garage

1. Open the **[official download page](https://github.com/NotHGM/save-garage/releases/latest)**.
2. Scroll to the **very bottom**, to the list named **Assets**. The file names higher up on the page are only text and can't be clicked. If the list is closed, click **Assets** to open it.
3. Click the file that ends in **`windows-x64-setup.exe`**.

<p align="center"><img src="images/install/1-download-save-garage.gif" alt="Animation: scroll to Assets at the bottom of the page and click the file that ends in setup.exe" width="85%"></p>

**Which file is the right one?** Only this one. The number in the name changes with each version.

<p align="center"><img src="images/install/which-file.png" alt="The Assets list with the file that ends in windows-x64-setup.exe marked" width="85%"></p>

## Step 2: Install Save Garage

1. Open your **Downloads** folder and double-click the file.
2. Windows may show a blue box, **Windows protected your PC**. If you got the file from the official page in step 1, click **More info**, then **Run anyway**. If you got it anywhere else, delete it and go back to step 1.
3. Click **Next**. **Keep the folder it offers** and click **Install**.
4. Tick **Put a shortcut on the desktop**, then click **Finish**.

<p align="center"><img src="images/install/2-install.gif" alt="Animation: More info, Run anyway, Next, Install, tick the desktop shortcut, Finish" width="85%"></p>

If Windows Firewall asks about Save Garage or Python, allow it on **private networks**. Save Garage needs that to reach your PS5.

## Step 3: Download SAVECAR_builder

1. Open the **[SAVECAR_builder page](https://github.com/Barryhuynh03/SAVECAR_Builder)** and scroll to the top.
2. Click the green **Code** button, then **Download ZIP**.
3. Open **Downloads**, right-click **SAVECAR_Builder-main** and choose **Extract All…**, then **Extract**.
4. Open the new folder. If there is another **SAVECAR_Builder-main** inside, open that one too. Stop when you see `savecar_builder` and `SAVECAR_builder`.

<p align="center"><img src="images/install/3-download-tool.gif" alt="Animation: click Code, Download ZIP, then extract the ZIP file" width="85%"></p>

Leave this window open.

## Step 4: Copy two things into Save Garage

1. Copy this line:

   ```
   %LOCALAPPDATA%\Programs\Save Garage\app
   ```

2. Press **Windows + R**, paste the line and click **OK**. Save Garage's `app` folder opens.
3. Go back to the window from step 3. Click the folder **`savecar_builder`**, hold **Ctrl** and click the file **`SAVECAR_builder`**. Press **Ctrl + C**.
4. Click an empty spot in the `app` folder and press **Ctrl + V**.

<p align="center"><img src="images/install/4-copy-files.gif" alt="Animation: open the app folder with Windows + R, then copy the folder and the file into it" width="85%"></p>

The two names look almost the same, and you need **both**:

| Name | What it is |
|---|---|
| `savecar_builder` | A yellow folder |
| `SAVECAR_builder` | A file that starts the tool. Windows may show it as `SAVECAR_builder.bat` |

**It should look like the right side of this picture**, next to `engine` and `python`:

<p align="center"><img src="images/install/app-folder.png" alt="The app folder with savecar_builder and SAVECAR_builder added next to engine and python" width="85%"></p>

## Step 5: Build your first car

1. In the `app` folder, double-click the file **`SAVECAR_builder`**. A black window opens, then the tool opens in your browser. **Keep the black window open** while you use the tool.
2. Find a car and click it.
3. Open **Styles**, pick a style and click **Tune this car**. Don't like it? Click again for another one.
4. Click **Make code**, then **Copy code**.

<p align="center"><img src="images/install/5-first-car.gif" alt="Animation: start the tool, pick a car and a style, tune it, make the code and copy it" width="85%"></p>

The car in the animation is there because 3D files were added. The tool works without them, so **No 3D file for this car** is not an error. Want to see the cars? See [the 3D part](#optional-see-your-cars-in-3d) below.

## Step 6: Put the car in your save

**Back up your save first, and try one car.**

1. Open Save Garage and load your save, until you reach **5 Edit**. New to it? Read [its own guide](https://savegarage.dev/guide) first.
2. Scroll down and open **Cars and garages**, then click **Share & import**.
3. Click in the **Vehicle code** box, press **Ctrl + V** and click **Read the code**.
4. Check that the preview shows your car.
5. Under **Where it goes**, pick a free spot in a garage. If you pick a car instead, the new one **replaces** it.
6. Click **Add to my changes**, then **Save edits to this save** at the bottom of the page.
7. Send the save back to your console with **6 Send back**, as Save Garage shows you.

<p align="center"><img src="images/install/6-import-code.gif" alt="Animation: in Save Garage, open Cars and garages, then Share and import, paste the code, read it, pick a spot, add it and save" width="85%"></p>

No free spot? Make room in a garage first, or pick a car you don't need any more.

**Next time**, open the `app` folder and double-click `SAVECAR_builder`. For a shortcut, right-click that file and choose **Send to > Desktop (create shortcut)**. On Windows 11, choose **Show more options** first.

## Optional: See your cars in 3D

The tool works without this. With 3D files you see the car, the parts you pick and the paint.

SAVECAR_builder reads the same high-quality set as Save Garage's **Import 3D models**. It is one file, named **`mm-hq.zip`**. The set is not part of this project, and we don't host it or link to it. If you have questions about it, ask in **Save Garage's Discord** (the **Join Discord** button at the top of Save Garage). Only use files you are allowed to use.

**If you have `mm-hq.zip`:**

1. Put it in a folder where it can stay. **Don't unzip it.**
2. Start SAVECAR_builder and click **3D files** at the top right.
3. Click **Choose a .zip**, pick `mm-hq.zip` and click **Open**. A big file can take a moment.
4. When it says **Added.**, click **Close**.
5. Pick a car. Cars with a 3D file have a small **3D** mark in the list, and **Has 3D** shows only those.

<p align="center"><img src="images/install/7-add-3d-files.gif" alt="Animation: click 3D files, choose mm-hq.zip, then pick a car and see it in 3D" width="85%"></p>

**Don't move or delete the file afterwards.** The tool reads it from that place each time.

**Already unzipped it?** Click **Choose a folder** and pick the `mm-hq` folder. **Already imported it into Save Garage?** You don't have to do anything: the tool finds it by itself.

**Don't have the file?** Save Garage can keep the cars you look at:

1. Close Save Garage. In SAVECAR_builder, open **3D files** and click **Keep 3D models**. If the button isn't there, it is on already or Save Garage hasn't been started yet.
2. Start Save Garage, open a car in 3D and wait until it has loaded.
3. Back in SAVECAR_builder, open **3D files** and click **Rescan Save Garage**.

You do this once for each car.

## Something went wrong?

| What you see | What to do |
|---|---|
| Windows can't find the folder in step 4 | Save Garage is in another folder. Right-click its desktop icon, choose **Open file location**, then open `app` |
| `python\python.exe was not found` | `SAVECAR_builder` is in the wrong place. Move both items into the `app` folder, next to `python` |
| The black window says it can't find `engine`, or closes at once | The folder `savecar_builder` is missing or in the wrong place. Do step 4 again and copy **both** items |
| Windows warns about `SAVECAR_builder` | Windows does this with files from the internet. If you downloaded it from this page, choose **Run**, or **More info > Run anyway** |
| The browser doesn't open | Look in the black window for an address that starts with `http://127.0.0.1` and open it in your browser |
| Save Garage can't read the code | Copy it again with the **Copy code** button. **Copy studio code** is a different kind and doesn't work in this box |
| Cars no longer show in 3D | `mm-hq.zip` was moved, renamed or deleted. Open **3D files** and choose it again |
| The page stopped working | The black window was closed. Double-click `SAVECAR_builder` again |
| The tool is gone after you moved or uninstalled Save Garage | Do steps 3 and 4 again. Your saved builds are kept |

Still stuck? [Open an issue](https://github.com/Barryhuynh03/SAVECAR_Builder/issues) with a screenshot.

## Good to know

- **Updating Save Garage** keeps SAVECAR_builder.
- **Using the `.zip` version of Save Garage?** Skip steps 1 and 2. In step 4, open the `app` folder next to `Start Save Garage.bat` instead.
