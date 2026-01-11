# YouTube Subscriptions to OPML Generator
This script takes a saved HTML file of your [full YouTube subscriptions](https://www.youtube.com/feed/channels) page and generates an OPML file for RSS readers, such as [inoreader](https://inoreader.com/). 

## Usage
0. Have Python 3 installed.
1. Install required packages:
   ```
   pip install -r requirements.txt
   ```
2. Go to [YouTube Subscriptions](https://www.youtube.com/feed/channels).
    - Or manually open YouTube $\rightarrow$ click "Subscriptions" $\rightarrow$ click "All subscriptions" on the top right.
3. Right click $\rightarrow$ Save As Complete HTML $\rightarrow$ Save into the `data` folder.
    - Name does not matter, the script will automatically use the most recently modified file.
4. Double click `GenerateOPML.bat`.
    - or manually run `python Converter.py`.
5. The generated OPML file will be in the `out` folder named `Youtube-Subscriptions-OPML-<date>.opml`.
6. Import the OPML file into your RSS reader of choice!

## Notes
The script scrapes **every** YouTube channel to get unique IDs (unfortunately needed since YouTube doesn't embed them on the all subscriptions page and the XML links require the channel identifiers) so there's a one second delay to avoid YouTube slapping you with a rate limit or worse. If you have a large number of subscriptions, it may take a while to complete - but that's what `tqdm` is for.

It traverses YouTube's DOM (HTML), so if YouTube updates their site it may break the script. Works as of 1/11/26. 