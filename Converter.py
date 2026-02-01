import requests 
import time 
from os import path, makedirs 
from glob import glob 
from bs4 import BeautifulSoup  
from tqdm import tqdm
from yaml import safe_load, safe_dump 

OPML_URL_PREFIX = "https://www.youtube.com/feeds/videos.xml?channel_id="

OUT_CACHE_FILENAME = "out/running-subscription-id-map.yaml"
OUT_OPML_FILENAME_TEMPLATE = "out/Youtube-Subscriptions-OPML-{}.opml"

def getAllSubscriptionURLs(soup):
    channels = soup.find_all("a", id="main-link")
    return [channel.get("href") for channel in channels]

def getChannelUID(channelURL, existingSubscriptionMap) -> str:
    if channelURL in existingSubscriptionMap:
        return existingSubscriptionMap[channelURL]

    res = requests.get(channelURL)
    time.sleep(1.05) # try and avoid rate limit "shenanigans" 
    resSoup = BeautifulSoup(res.content, "html.parser")
    identifierElement = resSoup.find("meta", itemprop="identifier")
    try:
        channelID = str(identifierElement.get("content"))
        existingSubscriptionMap[channelURL] = channelID 
        return channelID
    except:
        print(f"Could not find channel identifier HTML element for URL {channelURL}. YouTube probably updated their site and broke the script, nice.")
        print("Debug info appended to out/debug.txt")
        with open("out/debug.txt", "a", encoding="utf-8") as debugFile:
            debugFile.write(f"Failed to get channel ID for URL: {channelURL}\n")
            debugFile.write(res.content.decode("utf-8"))
            debugFile.write("\n\n")
        raise ValueError("Could not find channel identifier HTML element.")

if __name__ == "__main__":
    # Create `data` and `out` directories if they don't exist
    makedirs("data", exist_ok=True)
    makedirs("out", exist_ok=True)

    # Get running list (cache) of existing YouTube sub channel IDs to avoid re-querying them 
    try:
        with open(OUT_CACHE_FILENAME, "r", encoding="utf-8") as f:
            existingSubscriptionMap = safe_load(f) 
    except FileNotFoundError:
        existingSubscriptionMap = {}  

    # iterate over every file in current dir to find *.html files and then select last modified 
    listOfFiles = glob('data/*.html')

    if len(listOfFiles) == 0:
        print("No HTML files found in 'data' directory. Please download your YouTube subscriptions HTML file and place it in the 'data' directory.")
        print("You can download it from: https://www.youtube.com/feed/channels")
        exit(1)

    lastModifiedFile = max(listOfFiles, key=path.getctime)
    print(f"Using the most recently modified HTML file: {lastModifiedFile}")

    allChannelUIDs = [] 
    with open(lastModifiedFile, "r", encoding="utf-8") as youtubeSubsHTML:
        soup = BeautifulSoup(youtubeSubsHTML, "html.parser")
        subscriptionURLs = getAllSubscriptionURLs(soup)
        for url in tqdm(subscriptionURLs):
            try:
                channelID = getChannelUID(url, existingSubscriptionMap)
                channelName = url[url.rindex("/")+1:]
                channelRSS = OPML_URL_PREFIX + channelID
                allChannelUIDs.append((channelName, channelRSS))
            except Exception as e:
                print(f"Error processing URL {url}: {e}, skipping!")
    
    currentDate = time.strftime("%Y-%m-%d")
    outputFilename = OUT_OPML_FILENAME_TEMPLATE.format(currentDate)
    with open(outputFilename, "w", encoding="utf-8") as outputFile:
        outputFile.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        outputFile.write('<opml version="2.0">\n')
        outputFile.write('  <head>\n')
        outputFile.write(f'    <title>YouTube Subscriptions as of {currentDate}</title>\n')
        outputFile.write('  </head>\n')
        outputFile.write('  <body>\n')
        for url, rssURL in allChannelUIDs:
            outputFile.write(f'    <outline type="rss" text="{url}" xmlUrl="{rssURL}"/>\n')
        outputFile.write('  </body>\n')
        outputFile.write('</opml>\n') 

    # cache updated subscription map 
    with open("out/running-subscription-id-map.yaml", "w", encoding="utf-8") as f:
        safe_dump(existingSubscriptionMap, f)

    print(f"OPML file generated: {outputFilename} with {len(allChannelUIDs)} subscriptions!")