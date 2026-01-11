import requests 
import time 
from bs4 import BeautifulSoup 
from tqdm import tqdm

OPML_URL_PREFIX = "https://www.youtube.com/feeds/videos.xml?channel_id="

def getAllSubscriptionURLs(soup):
    channels = soup.find_all("a", id="main-link")
    return [channel.get("href") for channel in channels]

def getChannelUID(channelURL):
    res = requests.get(channelURL)
    resSoup = BeautifulSoup(res.content)
    return resSoup.find("meta", itemprop="identifier").get("content")

if __name__ == "__main__":
    # iterate over every file in current dir to find *.html files and then select last modified 
    import os
    import glob
    listOfFiles = glob.glob('*.html')
    lastModifiedFile = max(listOfFiles, key=os.path.getctime)
    allChannelUIDs = [] 
    with open(lastModifiedFile, "r", encoding="utf-8") as youtubeSubsHTML:
        soup = BeautifulSoup(youtubeSubsHTML, "html.parser")
        subscriptionURLs = getAllSubscriptionURLs(soup)
        for url in tqdm(subscriptionURLs):
            channelID = getChannelUID(url)
            time.sleep(0.369) # try and avoid rate limit 
            channelRSS = OPML_URL_PREFIX + channelID
            allChannelUIDs.append(channelRSS)
    
    currentDate = time.strftime("%Y-%m-%d")
    outputFilename = f"Youtube-Subscriptions-OPML-{currentDate}.opml"
    with open(outputFilename, "w", encoding="utf-8") as outputFile:
        outputFile.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        outputFile.write('<opml version="2.0">\n')
        outputFile.write('  <head>\n')
        outputFile.write(f'    <title>YouTube Subscriptions as of {currentDate}</title>\n')
        outputFile.write('  </head>\n')
        outputFile.write('  <body>\n')
        for rssURL in allChannelUIDs:
            outputFile.write(f'    <outline type="rss" xmlUrl="{rssURL}"/>\n')
        outputFile.write('  </body>\n')
        outputFile.write('</opml>\n') 