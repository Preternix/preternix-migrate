"""preternix_compat.py: drop-in output-column normalizer for Preternix Actors on Apify.

Run a Preternix Actor (called by its immutable Actor ID) and get rows back with the column names of the Actor
you used before, so downstream code, sheets and n8n or Make flows keep working. One file, standard library only,
Python 3.8+.

    from preternix_compat import normalize_rows, to_preternix_input, TARGETS
    job = to_preternix_input("clockworks/tiktok-scraper", saved_input)   # {"actorId", "target", "input", "warnings"}
    rows = normalize_rows("clockworks/tiktok-scraper", items)            # the columns your pipeline already reads

Every function takes the old Actor as "owner/name", "owner~name", its Apify Store URL or its Actor ID.
The mapping tables between BEGIN PAIRS and END PAIRS are generated from pairs.json (tools/embed_pairs.py).
Based on the Preternix drop-in adapters (11 pairs) and extended to 20 pairs.
"""
import calendar
import copy
import json
import math
import re
import time
from urllib.parse import unquote_plus

# BEGIN PAIRS
PAIRS = json.loads(r'''{"version":"2.0.0","checked":"2026-12-25","pairs":{"compass-crawler-google-places":{"rival":"compass/crawler-google-places","ours":"deepmine/google-maps-scraper","input":{"rules":[{"from":"scrapeSocialMediaProfiles","to":"enrichSocialProfiles","transform":"anyTrue"},{"from":"maximumLeadsEnrichmentRecords","drop":"Employee lead enrichment is not offered. Website emails, phones and social links come with scrapeContacts, which is on by default."},{"from":"leadsEnrichmentDepartments","drop":"Only used by employee lead enrichment, which is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead email verification is not offered. verifyEmails checks the format and mail domain of emails found on each website."},{"from":"scrapeTableReservationProvider","drop":"Table reservation provider data is not offered."},{"from":"scrapeOrderOnline","drop":"Online ordering data is not offered."},{"from":"maxQuestions","drop":"Questions and answers are not offered."},{"from":"includeWebResults","drop":"The web results section is not offered."},{"from":"scrapeDirectories","drop":"This switch is not offered."},{"from":"scrapeImageAuthors","drop":"This switch is not offered."},{"from":"enableCompetitorAnalysis","drop":"AI competitor analysis is not offered."},{"from":"maxCompetitorsToAnalyze","drop":"AI competitor analysis is not offered."},{"from":"allPlacesNoSearchAction","drop":"The Scrape all places mode is not offered. Search with searchStringsArray and an area instead."}],"shared":["searchStringsArray","locationQuery","maxCrawledPlacesPerSearch","language","categoryFilterWords","searchMatching","placeMinimumStars","website","skipClosedPlaces","scrapePlaceDetailPage","scrapeContacts","maxReviews","reviewsStartDate","reviewsSort","reviewsFilterString","reviewsOrigin","scrapeReviewsPersonalData","maxImages","countryCode","city","state","county","postalCode","customGeolocation","startUrls","placeIds"]},"output":{"keep":["tableReservationLinks","tableReservationProviders","bookingLinks","questionsAndAnswers","ownerUpdates","restaurantData","reviewsCount","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchPageUrl","searchString","inputPlaceId","inputStartUrl","language","rank","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state","emails","phones","phonesUncertain","linkedIns","twitters","instagrams","facebooks","youtubes","tiktoks","pinterests","discords","description","phone","phoneUnformatted","imagesCount","openingHours","additionalOpeningHours","claimThisBusiness","peopleAlsoSearch","additionalInfo","reviewsTags","placesTags","imageCategories","gasPrices","reserveTableUrl","googleFoodUrl","website","leadsEnrichment","parentPlaceUrl","hotelDescription","checkInDate","checkOutDate","similarHotelsNearby","hotelReviewSummary","hotelAds","subTitle","ownerDescription","menu","locatedIn","floor","plusCode","reviewsDistribution","wasOpenAtScrapeTime","popularTimesLiveText","popularTimesLivePercent","popularTimesHistogram"],"map":[],"notAvailable":["webResults","userPlaceNote","orderOnline","impressum","facebookProfiles","instagramProfiles","youtubeProfiles","tiktokProfiles","twitterProfiles","servicesLink","reviewsRemovedNotice","updatesFromCustomers","openingHoursBusinessConfirmationText","futureOpeningNote","isExternalServicePlace","externalServiceProvider","externalId"]},"sources":{"rivalColumns":"compass/crawler-google-places publishes no dataset schema; its place columns are read from lukaskrivka/google-maps-with-contact-details, which documents the same place format","ourColumns":"deepmine-mcp-server src/actors.json outputFields (last changed in commit 53743f6)"},"rivalId":"nwua9Gu5YrADL7ZDj","oursId":"tCSAxbHnQ5BBxJOFK"},"lukaskrivka-google-maps-with-contact-details":{"rival":"lukaskrivka/google-maps-with-contact-details","ours":"deepmine/google-maps-scraper","input":{"rules":[{"from":"scrapeSocialMediaProfiles","to":"enrichSocialProfiles","transform":"anyTrue"},{"from":"maximumLeadsEnrichmentRecords","drop":"Employee lead enrichment is not offered. Website emails, phones and social links come with scrapeContacts, which is on by default."},{"from":"leadsEnrichmentDepartments","drop":"Only used by employee lead enrichment, which is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead email verification is not offered. verifyEmails checks the format and mail domain of emails found on each website."},{"from":"scrapeTableReservationProvider","drop":"Table reservation provider data is not offered."},{"from":"scrapeOrderOnline","drop":"Online ordering data is not offered."},{"from":"maxQuestions","drop":"Questions and answers are not offered."},{"from":"includeWebResults","drop":"The web results section is not offered."},{"from":"scrapeDirectories","drop":"This switch is not offered."}],"shared":["searchStringsArray","locationQuery","maxCrawledPlacesPerSearch","language","categoryFilterWords","searchMatching","placeMinimumStars","website","skipClosedPlaces","scrapePlaceDetailPage","countryCode","city","state","county","postalCode","customGeolocation","startUrls"]},"output":{"keep":["tableReservationLinks","tableReservationProviders","bookingLinks","questionsAndAnswers","ownerUpdates","restaurantData","reviewsCount","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchPageUrl","searchString","inputPlaceId","inputStartUrl","language","rank","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state","emails","phones","phonesUncertain","linkedIns","twitters","instagrams","facebooks","youtubes","tiktoks","pinterests","discords","description","phone","phoneUnformatted","imagesCount","openingHours","additionalOpeningHours","claimThisBusiness","peopleAlsoSearch","additionalInfo","reviewsTags","placesTags","imageCategories","gasPrices","reserveTableUrl","googleFoodUrl","website","leadsEnrichment","parentPlaceUrl","hotelDescription","checkInDate","checkOutDate","similarHotelsNearby","hotelReviewSummary","hotelAds","subTitle","ownerDescription","menu","locatedIn","floor","plusCode","reviewsDistribution","wasOpenAtScrapeTime","popularTimesLiveText","popularTimesLivePercent","popularTimesHistogram"],"map":[],"notAvailable":["webResults","userPlaceNote","orderOnline","impressum","facebookProfiles","instagramProfiles","youtubeProfiles","tiktokProfiles","twitterProfiles","servicesLink","reviewsRemovedNotice","updatesFromCustomers","openingHoursBusinessConfirmationText","futureOpeningNote","isExternalServicePlace","externalServiceProvider","externalId"]},"sources":{"rivalColumns":"dataset schema fields of the live lukaskrivka/google-maps-with-contact-details build 0.0.505","ourColumns":"deepmine-mcp-server src/actors.json outputFields (last changed in commit 53743f6)"},"rivalId":"WnMxbsRLNbPeYL6ge","oursId":"tCSAxbHnQ5BBxJOFK"},"compass-google-maps-reviews-scraper":{"rival":"compass/google-maps-reviews-scraper","ours":"deepmine/google-maps-reviews-scraper","input":{"rules":[],"shared":["startUrls","placeIds","maxReviews","reviewsSort","reviewsStartDate","reviewsFilterString","language","reviewsOrigin","personalData"]},"output":{"keep":["text","textTranslated","publishAt","publishedAtDate","likesCount","reviewId","reviewUrl","stars","rating","responseFromOwnerDate","responseFromOwnerText","reviewImageUrls","reviewContext","reviewDetailedRating","reviewOrigin","visitedIn","originalLanguage","translatedLanguage","name","reviewerId","reviewerUrl","reviewerNumberOfReviews","reviewerPhotoUrl","isLocalGuide","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","reviewsCount","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchString","inputPlaceId","inputStartUrl","language","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state"],"map":[["rank","placeRank"]],"notAvailable":["searchPageUrl"]},"sources":{"rivalColumns":"dataset schema fields of the live compass/google-maps-reviews-scraper build 0.0.577","ourColumns":"Actor source dataset schema, satellites/google-maps-reviews-scraper (commit 16419f1)"},"rivalId":"Xb8osYTtOjlsgI6k9","oursId":"ncYI1IULrE3QcWDZj"},"apify-instagram-scraper":{"rival":"apify/instagram-scraper","ours":"deepmine/instagram-scraper","input":{"rules":[],"shared":["resultsType","directUrls","resultsLimit","onlyPostsNewerThan","search","searchType","searchLimit","addParentData"]},"output":{"keep":["alt","audioUrl","average","biography","businessAddress","businessCategoryName","caption","carouselImageCount","carouselImages","category","childPosts","coauthorProducers","commentUrl","commentsCount","difficulty","dimensionsHeight","dimensionsWidth","displayUrl","externalUrl","externalUrlShimmed","externalUrls","facebookPage","fbLikeCount","fbid","firstComment","followersCount","followsCount","frequent","fullName","hasChannel","hasPublicStory","hashtags","highlightReelCount","hours","id","ig_business","igtvVideoCount","images","inputUrl","isBusinessAccount","isCommentsDisabled","isPinned","joinedRecently","lat","latestComments","latestIgtvVideos","latestPosts","likesCount","lng","locationId","locationName","location_address","location_city","location_id","location_zip","media","media_count","mentions","music","musicInfo","name","originalHeight","originalWidth","owner","ownerFullName","ownerId","ownerProfilePicUrl","ownerUsername","paidPartnership","phone","postUrl","posts","postsCount","postsPerDay","price_range","private","productType","profilePicUrl","profilePicUrlHD","rare","related","relatedAverage","relatedFrequent","relatedProfiles","relatedRare","replies","repliesCount","searchSource","searchTerm","shortCode","slug","sponsors","taggedUsers","text","threadsNetProfile","timestamp","type","url","username","verified","videoDuration","videoPlayCount","videoUrl"],"map":[["igPlayCount","videoPlayCount"],["sharesCount","shares"],["reshareCount","shares"],["website","externalUrl"]],"notAvailable":["fbPlayCount","isRestrictedProfile","restrictionReason","topPosts","address"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"shu8hvrXbJbY3Eb9W","oursId":"wUmOKV5HV0IaQ4r4d"},"apify-instagram-reel-scraper":{"rival":"apify/instagram-reel-scraper","ours":"deepmine/instagram-reels-search","input":{"rules":[{"special":"igReelUsernames"},{"from":"resultsLimit","to":"maxReelsPerProfile"},{"from":"skipTrialReels","pass":"Trial reels are not separated on this Actor yet, so this switch has no effect."},{"from":"includeSharesCount","drop":"Share counts are already in every row as shareCount, at no extra charge."},{"from":"includeDownloadedVideo","drop":"Video files are not stored. Every row has a videoUrl link instead."}],"shared":["onlyPostsNewerThan","skipPinnedPosts","includeTranscript","proxyConfiguration"]},"output":{"keep":["caption","shortCode","fbLikeCount","sponsors","locationName","locationId","isCommentsDisabled","videoUrl","audioUrl","images","firstComment","latestComments","transcript","inputUrl","productType","isPinned","alt"],"map":[["id","reelId"],["type","mediaType","igType"],["url","reelUrl"],["hashtags","hashtags","nullToList"],["mentions","mentions","nullToList"],["commentsCount","comments"],["likesCount","likes"],["videoPlayCount","plays"],["igPlayCount","plays"],["reshareCount","shareCount"],["sharesCount","shareCount"],["timestamp","postedAt","isoMillis"],["displayUrl","cover"],["dimensionsHeight","videoHeight"],["dimensionsWidth","videoWidth"],["videoDuration","durationSeconds"],["ownerUsername","authorUsername"],["ownerFullName","authorFullName"],["ownerId","authorId"],["ownerProfilePicUrl","authorAvatar"],["paidPartnership","isPaidPartnership"],["coauthorProducers","collaborators"],["taggedUsers","taggedUsers",{"fn":"itemsMap","map":{"username":"username","id":"id","full_name":"fullName","is_verified":"isVerified","profile_pic_url":"profilePicUrl"}}],["musicInfo.artist_name","audioArtist"],["musicInfo.song_name","audioTitle"],["musicInfo.uses_original_audio","isOriginalAudio"],["musicInfo.audio_id","audioId"],["searchTerm","keyword"]],"notAvailable":["originalHeight","originalWidth","fbPlayCount","childPosts","affiliate","downloadedVideo","facebookPage","threadsNetProfile"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"xMc5Ga1oCONPmWJIa","oursId":"snzcjRT2aFXVctn7N"},"apify-instagram-profile-scraper":{"rival":"apify/instagram-profile-scraper","ours":"deepmine/instagram-profile-scraper","input":{"rules":[{"from":"includeAboutSection","drop":"About-account data (date joined, country of origin) is not offered. Bio, links, category and public contact fields come with includeDetails, which is on by default."}],"shared":["usernames"]},"output":{"keep":["id","username","url","fullName","biography","externalUrl","externalUrlShimmed","externalUrls","followersCount","followsCount","hasChannel","highlightReelCount","isBusinessAccount","joinedRecently","businessCategoryName","private","verified","profilePicUrl","profilePicUrlHD","facebookPage","igtvVideoCount","relatedProfiles","latestIgtvVideos","postsCount","latestPosts","hasPublicStory","businessAddress","fbid","threadsNetProfile","inputUrl"],"map":[],"notAvailable":["isRestrictedProfile","restrictionReason","searchTerm","searchSource","error","errorDescription","requestErrorMessages"]},"sources":{"rivalColumns":"dataset schema fields of the live apify/instagram-profile-scraper build 0.0.739","ourColumns":"dataset schema fields of the live deepmine/instagram-profile-scraper build 0.29.1"},"rivalId":"dSCLg0C3YEZ83HzYX","oursId":"1KZWzXLQKCUEM7zyC"},"clockworks-tiktok-scraper":{"rival":"clockworks/tiktok-scraper","ours":"deepmine/tiktok-scraper","input":{"rules":[{"from":"postURLs","to":"startUrls","append":true},{"from":"resultsPerPage","to":"resultsPerInput"},{"from":"profileScrapeSections","to":"profileSections"},{"from":"oldestPostDateUnified","to":"postedAfter"},{"from":"newestPostDate","to":"postedBefore"},{"from":"leastDiggs","to":"minLikes"},{"from":"mostDiggs","to":"maxLikes"},{"from":"searchSection","to":"searchType","map":{"/video":"videos","/user":"creators"},"dropValues":[""]},{"from":"videoSearchSorting","to":"sortOrder","map":{"MOST_RELEVANT":"relevance","MOST_LIKED":"mostLikes","LATEST":"mostRecent"}},{"from":"videoSearchDateFilter","to":"datePosted","map":{"ALL_TIME":"allTime","PAST_24_HOURS":"today","PAST_WEEK":"thisWeek","PAST_MONTH":"thisMonth","LAST_3_MONTHS":"3months","LAST_6_MONTHS":"6months"}},{"from":"topLevelCommentsPerPost","to":"maxCommentsPerVideo"},{"from":"commentsPerPost","to":"maxCommentsPerVideo"},{"from":"downloadSubtitlesOptions","to":"includeSubtitles","map":{"NEVER_DOWNLOAD_SUBTITLES":false,"DOWNLOAD_SUBTITLES":true,"DOWNLOAD_AND_TRANSCRIBE_VIDEOS_WITHOUT_SUBTITLES":true,"TRANSCRIBE_ALL_VIDEOS":true}},{"from":"proxyCountryCode","to":"proxyCountryCode","dropValues":["None",""]},{"from":"maxFollowersPerProfile","drop":"Follower lists are not collected."},{"from":"maxFollowingPerProfile","drop":"Following lists are not collected."},{"from":"scrapeRelatedVideos","drop":"Related videos are not collected."},{"from":"scrapeRelatedSearchWords","drop":"Rows already carry relatedSearches when TikTok shows them."},{"from":"aiVideoDescription","drop":"AI video descriptions are not generated."},{"from":"aiVideoSummary","drop":"AI video summaries are not generated."},{"from":"shouldDownloadAvatars","drop":"Avatar files are not stored. authorMeta.avatar holds the link."},{"from":"shouldDownloadMusicCovers","drop":"Sound cover files are not stored. musicMeta.coverMediumUrl holds the link."},{"from":"shouldDownloadVideos","pass":"Video file storage depends on the Actor version you run. Every row has a videoUrl link."},{"from":"shouldDownloadCovers","pass":"Cover file storage depends on the Actor version you run. Every row has a cover link."},{"from":"shouldDownloadSlideshowImages","pass":"Slideshow file storage depends on the Actor version you run. Rows carry the image links."},{"from":"videoKvStoreIdOrName","pass":"Only used when file storage is on."}],"shared":["hashtags","profiles","searchQueries","profileSorting","excludePinnedPosts","maxProfilesPerQuery","maxRepliesPerComment","scrapeAdditionalAuthorMeta","proxyConfiguration"]},"output":{"keep":["isAd","isPinned","isSponsored","hasTikTokShopProduct","isAiGenerated"],"map":[["id","videoId"],["text","caption","nullToEmpty"],["textLanguage","captionLanguage"],["createTime","postedAt","isoToEpoch"],["createTimeISO","postedAt","isoMillis"],["webVideoUrl","url"],["locationCreated","country"],["authorMeta.id","creatorId"],["authorMeta.name","creator"],["authorMeta.profileUrl","creator","tiktokProfileUrl"],["authorMeta.nickName","creatorName"],["authorMeta.verified","creatorVerified"],["authorMeta.signature","creatorBio","nullToEmpty"],["authorMeta.bioLink","creatorBioLink"],["authorMeta.originalAvatarUrl","creatorAvatar"],["authorMeta.avatar","creatorAvatar"],["authorMeta.privateAccount","creatorPrivate"],["authorMeta.ttSeller","ttSeller"],["authorMeta.following","creatorFollowing"],["authorMeta.friends","creatorFriends"],["authorMeta.fans","followers"],["authorMeta.heart","creatorLikes"],["authorMeta.video","creatorVideos"],["authorMeta.digg","creatorLikedVideos"],["musicMeta.musicName","music"],["musicMeta.musicAuthor","soundAuthor"],["musicMeta.musicOriginal","soundIsOriginal"],["musicMeta.playUrl","soundAudioUrl"],["musicMeta.coverMediumUrl","soundCover"],["musicMeta.originalCoverMediumUrl","soundCover"],["musicMeta.musicId","soundId"],["musicMeta.musicAlbum","soundAlbum"],["mediaUrls","*","emptyList"],["videoMeta.height","height"],["videoMeta.width","width"],["videoMeta.duration","durationSeconds"],["videoMeta.coverUrl","cover"],["videoMeta.originalCoverUrl","cover"],["videoMeta.definition","definition"],["videoMeta.format","format"],["videoMeta.subtitleLinks","subtitleLinks","clockworksSubtitles"],["videoMeta.downloadAddr","videoUrl"],["diggCount","likes"],["shareCount","shares"],["playCount","plays"],["collectCount","saves"],["commentCount","comments"],["repostCount","reposts"],["detailedMentions","mentionedUsers","clockworksMentions"],["isSlideshow","isPhotoPost","isTrue"],["hashtags","hashtags",{"fn":"itemsWrap","key":"name"}],["mentions","mentions","prefixAt"]],"special":["clockworksSource","clockworksSlideshow","clockworksLocation"],"notAvailable":["commentsDatasetUrl","effectStickers","isStory","isMuted","authorMeta.roomId","videoMeta.originalDownloadAddr"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"GdWCkxBtKWOsKjdch","oursId":"vWLDh80tLmggRWba3"},"xmolodtsov-tiktok-search-scraper":{"rival":"xmolodtsov/tiktok-search-scraper","ours":"deepmine/tiktok-search-api","input":{"rules":[{"from":"searchMode","to":"searchMode","map":{"VIDEOS":"videos","CREATORS":"creators"}},{"from":"maxItems","to":"maxVideosTotal"},{"from":"maxItemsPerKeyword","to":"maxVideosPerKeyword"},{"from":"dateRange","to":"datePosted","dropValues":["ALL"],"map":{"THIS_WEEK":"thisWeek","THIS_MONTH":"thisMonth","LAST_3_MONTHS":"3months","LAST_6_MONTHS":"6months"}},{"from":"serverSideSorting","to":"sortOrder","dropValues":["OFF"],"map":{"MOST_LIKED":"mostLikes"}},{"from":"sortType","to":"sortOrder","map":{"RELEVANCE":"relevance","MOST_LIKED":"mostLikes","DATE_POSTED":"mostRecent"}},{"from":"maxPostsPerAuthor","to":"maxVideosPerAuthor"},{"from":"includeTranscript","to":"includeTranscripts"},{"from":"searchCountry","drop":"Searching from another country is not offered."},{"from":"downloadVideos","drop":"Video files are not stored. Every row has a videoUrl link."},{"from":"videoQuality","drop":"Only used with downloadVideos, which is not offered."},{"from":"includeSlideshowImages","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"expansion","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"relevanceThreshold","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"maxRepliesPerComment","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"includeSearchKeywords","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"location","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"proxyConfiguration","drop":"No matching option on deepmine/tiktok-search-api; it is left out."}],"shared":["keywords","videoUrls","uniqueAuthors","commentsPerPost","includeAuthorProfile","transcriptLanguage","minLikes","maxLikes","minPlays","maxPlays"]},"output":{"keep":["keyword","id","likes","comments","shares","nickname","verified","videoCount"],"map":[["title","desc"],["views","plays"],["postPage","url"],["searchKeyword","keyword"],["uniqueId",["handle","author"]],["followerCount","followers"],["followingCount","following"],["heartCount","authorLikes"],["signature",["bio","authorBio"]],["avatarLarger","authorAvatarLarge"],["profileUrl",[["handle","tiktokProfileUrl"],["author","tiktokProfileUrl"]]]],"notAvailable":["uploadedAtFormatted","rank","type","avatarThumb","avatarMedium"]},"sources":{"rivalColumns":"dataset view columns of the live xmolodtsov/tiktok-search-scraper build 0.1.61","ourColumns":"dataset schema fields of the live deepmine/tiktok-search-api build 1.35.2"},"rivalId":"9ClZjZnyfJM6H05Uf","oursId":"1SpIR6vF0cL8oUfaU"},"clockworks-tiktok-comments-scraper":{"rival":"clockworks/tiktok-comments-scraper","ours":"deepmine/tiktok-comments-scraper","input":{"rules":[{"from":"postURLs","to":"videos","append":true},{"from":"topLevelCommentsPerPost","to":"maxCommentsPerVideo"},{"from":"commentsPerPost","to":"maxCommentsPerVideo"},{"special":"repliesSwitch"},{"from":"resultsPerPage","to":"videosPerProfile"},{"from":"profileScrapeSections","to":"profileSections"},{"from":"oldestPostDateUnified","to":"postedAfter"},{"from":"newestPostDate","to":"postedBefore"}],"shared":["profiles","profileSorting","excludePinnedPosts","maxRepliesPerComment","proxyConfiguration"]},"output":{"keep":["text","mentions","input"],"map":[["cid","commentId"],["createTime","postedAtTimestamp"],["createTimeISO","postedAt","isoMillis"],["diggCount","likes"],["replyCommentTotal","replies"],["uniqueId","commenterUsername"],["uid","commenterId"],["avatarThumbnail","commenterAvatar"],["repliesToId",["replyToCommentId","parentCommentId"]],["likedByAuthor","isLikedByCreator"],["pinnedByAuthor","isPinned"],["videoWebUrl","videoUrl"],["submittedVideoUrl","input"],["images","imageUrls","nullToList"],["sticker","stickerUrl"],["detailedMentions","mentionedUsers","clockworksMentions"]],"notAvailable":[]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"BDec00yAmCm1QbMEI","oursId":"ta2wlC3ylMM9Gio8v"},"streamers-youtube-scraper":{"rival":"streamers/youtube-scraper","ours":"deepmine/youtube-scraper","input":{"rules":[{"special":"youtubeTranscription"},{"from":"aiVideoDescription","pass":"AI video descriptions are not generated; the column stays empty."},{"from":"aiVideoSummary","pass":"AI video summaries are not generated; the column stays empty."}],"shared":["searchQueries","maxResults","maxResultsShorts","maxResultStreams","startUrls","transcriptionAndSubtitle","subtitlesLanguage","subtitlesFormat","sortingOrder","dateFilter","videoType","lengthFilter","isHD","hasSubtitles","hasCC","is3D","isLive","isBought","is4K","is360","hasLocation","isHDR","isVR180","oldestPostDate","sortVideosBy","aiVideoDescription","aiVideoSummary","saveSubsToKVS","preferAutoGeneratedSubtitles"]},"output":{"keep":["channelAvatarUrl","channelBannerUrl","channelDescription","channelId","channelJoinedDate","channelLocation","channelName","channelTotalVideos","channelTotalViews","channelUrl","channelUsername","collaborators","commentsCount","commentsTurnedOff","date","descriptionLinks","duration","fromYTUrl","hashtags","id","input","isAgeRestricted","isChannelVerified","isMembersOnly","isMonetized","isPaidContent","likes","location","numberOfSubscribers","order","subtitles","text","thumbnailUrl","title","transcriptionUrl","translatedText","translatedTitle","type","url","viewCount"],"map":[],"notAvailable":["aiVideoDescription","aiVideoSummary"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"h7sDV53CddomktSi5","oursId":"5VwXmeTWZgeo0fxXf"},"pintostudio-youtube-transcript-scraper":{"rival":"pintostudio/youtube-transcript-scraper","ours":"deepmine/youtube-transcript-scraper","input":{"rules":[{"from":"videoUrl","to":"urls","transform":"toList"},{"from":"targetLanguage","to":"languages","transform":"toList"}],"shared":[]},"output":{"keep":[],"map":[["data","transcript","pintoSegments"]],"notAvailable":[]},"sources":{"rivalColumns":"dataset schema fields of the live pintostudio/youtube-transcript-scraper build 1.0.63","ourColumns":"dataset schema fields of the live deepmine/youtube-transcript-scraper build 0.19.1"},"rivalId":"faVsWy9VTSNVIhWpR","oursId":"OWaOXhgz5ctv4lyHA"},"curious-coder-linkedin-jobs-scraper":{"rival":"curious_coder/linkedin-jobs-scraper","ours":"deepmine/linkedin-jobs-search","input":{"rules":[{"special":"linkedinUrls"},{"from":"datePosted","to":"postedWithin","map":{"anyTime":"anyTime","past24Hours":"past24Hours","pastWeek":"pastWeek","pastMonth":"pastMonth"}},{"from":"companyIds","to":"companies","append":true},{"from":"scrapeCompany","to":"includeCompanyDetails"},{"from":"limitPerSource","to":"maxResults","bounds":[1,null]},{"from":"count","to":"maxResults","bounds":[1,null]},{"from":"splitByLocation","drop":"Large searches are split by region and time window automatically."},{"from":"splitCountry","drop":"Large searches are split by region and time window automatically."},{"from":"autoConvertToAiSearch","drop":"Not needed: the classic job search filters are used directly."},{"special":"rivalHtmlOn"}],"shared":["keywords","location","geoId","distance","under10Applicants","proxyConfiguration"]},"output":{"keep":["title","companyLogo","location","benefits","applyUrl","jobPosterName","jobPosterTitle","jobPosterPhoto","employmentType","industries","descriptionHtml"],"map":[["id","jobId"],["link","jobUrl"],["companyName","company"],["companyLinkedinUrl","companyUrl"],["salaryInfo","salary","salaryInfo"],["postedAt","postedAt","dateOnly"],["applicantsCount","applicants","toText"],["descriptionText","description"],["jobPosterProfileUrl","jobPosterUrl"],["seniorityLevel","seniority"],["companyDescription","companyDescription"],["companyWebsite","companyWebsite"],["companySlogan","companySlogan"],["companyEmployeesCount","companyEmployeesOnLinkedIn"],["companyAddress.streetAddress","companyStreetAddress"],["companyAddress.addressLocality","companyCity"],["companyAddress.addressRegion","companyRegion"],["companyAddress.postalCode","companyPostalCode"],["companyAddress.addressCountry","companyCountry"],["postedAtRelative","postedTimeAgo"],["inputUrl","searchUrl"]],"notAvailable":["jobFunction","trackingId","refId"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"hKByXkMQaC5Qt9UMN","oursId":"0IXbIKrdAJaQ1rQVM"},"valig-linkedin-jobs-scraper":{"rival":"valig/linkedin-jobs-scraper","ours":"deepmine/linkedin-jobs-search","input":{"rules":[{"from":"datePosted","to":"postedWithin","map":{"":"anyTime","r86400":"past24Hours","r604800":"pastWeek","r2592000":"pastMonth"}},{"from":"companyName","to":"companies","append":true,"transform":"toList"},{"from":"companyId","to":"companies","append":true,"transform":"toList"},{"from":"limit","to":"maxResults","bounds":[1,null]},{"from":"skipJobId","to":"skipJobIds"},{"from":"titleInclude","to":"titleIncludes"},{"from":"titleExclude","to":"titleExcludes"},{"special":"linkedinUrlParams"}],"shared":["keywords","location","easyApply","under10Applicants","proxyConfiguration"]},"output":{"keep":["title","location","companyUrl","salary","postedTimeAgo","description","descriptionHtml"],"map":[["id","jobId"],["url","jobUrl"],["companyName","company"],["recruiterName","jobPosterName"],["recruiterUrl","jobPosterUrl"],["experienceLevel","seniority"],["contractType","employmentType"],["sector","industries"],["applyType","isEasyApply","applyType"],["postedDate","postedAt","dateOnly"],["applicationsCount","applicantsText"]],"notAvailable":["workType"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"RIGGeqD6RqKmlVoQU","oursId":"0IXbIKrdAJaQ1rQVM"},"trudax-reddit-scraper-lite":{"rival":"trudax/reddit-scraper-lite","ours":"deepmine/reddit-scraper","targets":["deepmine/reddit-scraper","deepmine/reddit-api"],"input":{"rules":[{"special":"trudaxSearchType"},{"special":"trudaxComments"},{"from":"searchCommunityName","to":"withinSubreddit","dropValues":[""]},{"from":"startUrls","to":"startUrls","transform":"urlObjects"},{"special":"trudaxSort"},{"special":"searchTimeFromTime"},{"from":"maxItems","to":"maxResults","bounds":[1,null]},{"from":"maxPostCount","to":"maxItemsPerSource","bounds":[1,100000]},{"from":"postDateLimit","to":"postedAfter"},{"from":"commentDateLimit","to":"onlyCommentsNewerThan"},{"from":"proxy","drop":"Proxies are picked automatically: datacenter first, residential only when Reddit refuses a request."},{"from":"includeMediaLinks","drop":"Media links, votes and comment counts are in every row already."},{"from":"skipUserPosts","drop":"User pages return posts and comments; filter by dataType if you only want one."},{"from":"skipCommunity","drop":"Community info rows are only added when you ask for them."},{"from":"maxCommunitiesCount","drop":"Use maxItemsPerSource to cap each source."},{"from":"maxUserCount","drop":"Use maxItemsPerSource to cap each source."},{"from":"scrollTimeout","drop":"No browser is used, so there is nothing to scroll."},{"from":"navigationTimeout","drop":"No browser is used, so there is no page navigation timeout."},{"from":"maxRequestRetries","drop":"Retries are automatic."},{"from":"debugMode","drop":"The run log already explains what each source returned."},{"from":"sessionToken","drop":"No Reddit login is needed or used."}],"targetRules":{"deepmine/reddit-api":[{"from":"searchType","to":"searchType","map":{"posts":"posts","comments":"comments","communities":"communities","users":"users"}},{"from":"onlyCommentsNewerThan","drop":"Use postedAfter on this Actor."}]},"shared":["searches","time","includeNSFW"]},"output":{"keep":["body","category","commentKarma","communityName","createdAt","dataType","description","flair","headerImage","id","imageUrls","isAd","isVideo","name","numberOfMembers","numberOfReplies","over18","parentId","parsedCommunityName","parsedId","postId","postKarma","scrapedAt","title","upVotes","url","userIcon","username"],"map":[["authorFlair",["authorFlair","authorFlairText"]],["numberOfComments",["numberOfComments","commentsCount"]],["upVoteRatio",["upVoteRatio","upvoteRatio"]],["userId",["userId","authorId"]],["thumbnailUrl",["thumbnailUrl","thumbnail"]],["html",["html","bodyHtml"]],["link",["link","contentUrl"]],["videoUrls",["videoUrls",["videoUrl","toList"]]]],"notAvailable":[]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"oAuCIx3ItNrs2okjQ","oursId":"avf0RUdxmNzcfNrQL"},"automation-lab-reddit-scraper":{"rival":"automation-lab/reddit-scraper","ours":"deepmine/reddit-scraper","targets":["deepmine/reddit-scraper","deepmine/reddit-api"],"input":{"rules":[{"from":"urls","to":"startUrls","append":true,"transform":"urlObjects"},{"from":"url","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"commentUrl","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"comment_url","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"searchQueries","to":"searches","append":true},{"from":"searchQuery","to":"searches","append":true,"transform":"toList","reverse":false},{"from":"searchSubreddit","to":"withinSubreddit"},{"from":"timeFilter","to":"time"},{"special":"searchTimeFromTime","timeKey":"timeFilter"},{"from":"maxPostsPerSource","to":"maxItemsPerSource","bounds":[1,100000]},{"from":"includeNsfw","to":"includeNSFW"},{"from":"commentSort","to":"commentSort","map":{"best":"confidence","confidence":"confidence","top":"top","new":"new","controversial":"controversial","old":"old","qa":"qa"},"dropValues":[""]},{"from":"outputFormat","to":"outputFormat","map":{"default":"standard","rag-markdown":"rag_markdown","jsonl-finetune":"jsonl-finetune"}},{"from":"deduplicatePosts","drop":"Duplicate posts are always removed."},{"from":"commentContextDepth","drop":"The available comment tree is returned and the target comment is flagged."},{"from":"mcpDestinationConnector","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpDestinationToolName","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpDestinationTarget","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpExportMaxItems","drop":"Use an Apify integration or webhook to send results elsewhere."}],"targetRules":{"deepmine/reddit-api":[{"from":"outputFormat","to":"outputFormat","map":{"standard":"json","rag_markdown":"rag_markdown"}},{"from":"commentContextMode","drop":"Comment context mode is offered on deepmine/reddit-scraper."},{"from":"filterKeywords","drop":"Keyword filters are offered on deepmine/reddit-scraper."},{"from":"filterKeywordMode","drop":"Keyword filters are offered on deepmine/reddit-scraper."}]},"shared":["sort","includeComments","maxCommentsPerPost","commentDepth","commentContextMode","filterKeywords","filterKeywordMode","postedAfter","postedBefore","proxyConfiguration"]},"output":{"keep":["title","body","url","createdAt","parentId","postId","postTitle","depth","isTargetComment","permalink","upvoteRatio"],"map":[["author",["author","username"]],["subreddit",["subreddit","parsedCommunityName"]],["score",["score","upVotes"]],["numComments",["numComments","commentsCount","numberOfComments"]],["type",["type","dataType"]],["isNSFW",["isNSFW","over18"]]],"notAvailable":["sourceCommentCount","extractedCommentCount","commentCoverage","targetCommentId","targetType","commentContextClassification"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"aYMxR9AqRjxmgzcwB","oursId":"avf0RUdxmNzcfNrQL"},"junglee-amazon-crawler":{"rival":"junglee/amazon-crawler","ours":"deepmine/amazon-scraper","input":{"rules":[],"shared":["categoryOrProductUrls","maxItemsPerStartUrl","language","proxyCountry","maxSearchPagesPerStartUrl","maxProductVariantsAsSeparateResults","maxOffers","scrapeSellers","useCaptchaSolver","scrapeProductVariantPrices","scrapeProductDetails","countryCode","zipCode","locationDeliverableRoutes"]},"output":{"keep":["title","url","asin","inStock","inStockText","brand","author","stars","reviewsCount","answeredQuestions","breadCrumbs","thumbnailImage","galleryThumbnails","highResolutionImages","description","features","attributes","variantAsins","variantAttributes","variantDetails","delivery","fastestDelivery","returnPolicy","support","bestsellerRanks","locationText","loadedCountryCode","monthlyPurchaseVolume","isAmazonChoice","amazonChoiceText","priceRange","productOverview","importantInformation","aPlusContent","brandStory","bookDescription","manufacturerAttributes","aiReviewsSummary","hasReviews","videosCount","condition","originalAsin","input","unNormalizedProductUrl","sustainabilityFeatures"],"map":[["price","*",{"fn":"money","value":"priceValue","currency":"currency"}],["listPrice","*",{"fn":"money","value":"listPriceValue","currency":"currency"}],["shippingPrice","*",{"fn":"money","value":"shippingPriceValue","currency":"currency"}],["starsBreakdown.5star","fiveStarPercent","pctToFraction"],["starsBreakdown.4star","fourStarPercent","pctToFraction"],["starsBreakdown.3star","threeStarPercent","pctToFraction"],["starsBreakdown.2star","twoStarPercent","pctToFraction"],["starsBreakdown.1star","oneStarPercent","pctToFraction"],["seller.name",["sellerName","soldBy"]],["seller.id","sellerId"],["seller.url","sellerUrl"],["seller.reviewsCount","sellerRatingsCount"],["seller.averageRating","sellerStars"],["reviewsLink","reviewsUrl"],["visitStoreLink","storeUrl"],["priceVariants","variantPrices"],["offers","offersJson","parseJson"],["productComparison","productComparisonAsins","asinObjects"]],"reverse":[["priceValue","price.value"],["currency","price.currency","currencyCode"],["price","price","moneyText"],["listPriceValue","listPrice.value"],["listPrice","listPrice","moneyText"],["shippingPriceValue","shippingPrice.value"],["shippingPrice","shippingPrice","moneyText"]],"notAvailable":["attributesMapped","bestsellerPageData","categoryPageData"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"BG3WDrGdteHgZgbPK","oursId":"GsN8igy4o34xIpKM8"},"apify-facebook-posts-scraper":{"rival":"apify/facebook-posts-scraper","ours":"deepmine/facebook-posts-scraper","input":{"rules":[{"special":"apifyCompatibleOn"}],"shared":["startUrls","resultsLimit","captionText","onlyPostsNewerThan","onlyPostsOlderThan"]},"output":{"keep":["facebookUrl","postId","url","time","timestamp","timeCreated","timestampCreated","text","textReferences","user","pageName","collaborators","likes","comments","shares","topReactionsCount","reactionLikeCount","reactionLoveCount","reactionHahaCount","reactionWowCount","reactionSadCount","reactionAngryCount","reactionCareCount","media","link","actionLink","previewTitle","previewDescription","previewSource","previewTarget","isVideo","viewsCount","videoPostViewCount","liveViewerCount","feedbackId","sharedPost","paidPartnership","topComments"],"map":[],"notAvailable":[]},"sources":{"rivalColumns":"dataset schema fields of the live apify/facebook-posts-scraper build 0.0.442","ourColumns":"dataset schema fields of the live deepmine/facebook-posts-scraper build 1.32.1"},"rivalId":"KoJrdxJCTtpon81KY","oursId":"XGivOUAkUfVQgA5h9"},"apify-facebook-comments-scraper":{"rival":"apify/facebook-comments-scraper","ours":"deepmine/facebook-comments-scraper","input":{"rules":[],"shared":["startUrls","resultsLimit","includeNestedComments","viewOption","onlyCommentsNewerThan"]},"output":{"keep":["facebookUrl","postTitle","postDescription","commentUrl","commentId","id","feedbackId","date","text","attachments","author","profileUrl","profileId","profileName","profilePicture","likesCount","commentsCount","threadingDepth","replyToCommentId","parentComment","parentReply"],"map":[["name","profileName"]],"notAvailable":["comments"]},"sources":{"rivalColumns":"dataset schema fields of the live apify/facebook-comments-scraper build 0.0.412","ourColumns":"dataset schema fields of the live deepmine/facebook-comments-scraper build 0.16.2"},"rivalId":"us5srxAYnsrkgUv2v","oursId":"zr30S8WDFvgRPbIBF"},"curious-coder-facebook-ads-library-scraper":{"rival":"curious_coder/facebook-ads-library-scraper","ours":"deepmine/meta-ad-library","input":{"rules":[{"from":"urls","to":"startUrls","transform":"urlObjects"},{"from":"limitPerSource","to":"maxAdsPerQuery"},{"from":"count","to":"maxAdsPerQuery"},{"from":"scrapeAdDetails","to":"includeAdDetails"},{"from":"scrapePageAds.activeStatus","to":"activeStatus"},{"from":"scrapePageAds.sortBy","to":"sortBy","map":{"impressions_desc":"impressions","most_recent":"recent"}},{"from":"scrapePageAds.countryCode","to":"country"},{"from":"proxy","to":"proxyConfiguration"},{"from":"scrapePageAds.period","drop":"Relative periods are not offered. Set dateFrom to a YYYY-MM-DD date instead."},{"from":"runTag","drop":"Run tags are not read by deepmine/meta-ad-library."}],"shared":[]},"output":{"keep":["spend","currency"],"map":[["page_name","pageName"],["ad_library_url","adLibraryUrl"],["is_active","isActive"],["ad_archive_id","adArchiveId"],["page_id","pageId"],["collation_count","collationCount"],["ads_count","adsCount"]],"notAvailable":["start_date_formatted","end_date_formatted","publisher_platform","reach_estimate","impressions_with_index","snapshot","categories","position","total","url","advertiser","aaa_info","targeted_or_reached_countries","transparency_by_location","is_transparency_by_location_eligible","verified_voice_context","regional_regulation_data","fev_info","violation_types","is_violating_eu_siep","pageInfo","page_is_deleted","ad_id","collation_id","start_date","end_date","total_active_time","is_aaa_eligible","gated_type","hide_data_status","contains_digital_created_media","contains_sensitive_content","has_user_reported","report_count","menu_items","state_media_run_label","runTag","error","errorCode","body"]},"sources":{"rivalColumns":"dataset view columns of the live curious_coder/facebook-ads-library-scraper build 2.7.30","ourColumns":"dataset schema fields of the live deepmine/meta-ad-library build 0.16.5"},"rivalId":"XtaWFhbtfxyzqrFmd","oursId":"wzZZyjZ3cBiGxpCix"},"apify-google-search-scraper":{"rival":"apify/google-search-scraper","ours":"deepmine/google-search-scraper","input":{"rules":[{"special":"googleQueries"},{"from":"searchLanguage","to":"languageCode","dropValues":[""]},{"from":"languageCode","to":"languageCode","dropValues":[""]},{"from":"countryCode","to":"countryCode","dropValues":[""]},{"from":"locationUule","to":"uule"},{"from":"quickDateRange","to":"tbs","transform":"qdr"},{"from":"fileTypes","to":"fileType","transform":"firstOfList"},{"from":"aiOverview","to":"includeAiOverview","transform":"alwaysTrue","reverse":false},{"from":"relatedToSite","drop":"Google no longer supports related: searches."},{"from":"focusOnPaidAds","pass":"Ads are returned when Google shows them; rows carry isPaid."},{"from":"saveHtml","drop":"Raw page HTML is not stored."},{"from":"saveHtmlToKeyValueStore","drop":"Raw page HTML is not stored."},{"from":"includeIcons","drop":"Result icons are not included."},{"from":"aiModeSearch","drop":"AI Mode answers are not collected yet."},{"from":"geminiSearch","drop":"Gemini answers are not collected."},{"from":"perplexitySearch","drop":"Perplexity answers are not collected."},{"from":"chatGptSearch","drop":"ChatGPT answers are not collected."},{"from":"copilotSearch","drop":"Copilot answers are not collected."},{"from":"websiteContentScraper","drop":"Result page contents are not collected."},{"from":"maximumLeadsEnrichmentRecords","drop":"Lead enrichment is not offered."},{"from":"leadsEnrichmentDepartments","drop":"Lead enrichment is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead enrichment is not offered."},{"from":"linkProspecting","drop":"Link prospecting is not offered."}],"shared":["maxPagesPerQuery","site","mobileResults","includeUnfilteredResults","resultsPerPage","maxConcurrency","proxyConfiguration"]},"output":{"keep":["type","position","title","url","displayedUrl","description","emphasizedKeywords"],"map":[["searchQuery","*","serpQuery"],["siteLinks","sitelinks","nullToList"],["date","date"]],"notAvailable":["productInfo"],"reverse":[["searchQuery","searchQuery.term"],["page","searchQuery.page"],["countryCode","searchQuery.countryCode","lower"],["languageCode","searchQuery.languageCode"],["searchUrl","searchQuery.url"]]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"nFJndFXA5zjCTuudP","oursId":"uc5ZtP1Rj3ehlCb5K"}},"schemas":{"deepmine/amazon-scraper":{"categoryOrProductUrls":{"type":"array"},"keywords":{"type":"array"},"maxItemsPerStartUrl":{"type":"integer","min":1},"scrapeProductDetails":{"type":"boolean"},"maxOffers":{"type":"integer","min":0},"scrapeSellers":{"type":"boolean"},"asins":{"type":"array"},"domain":{"type":"string"},"sort":{"type":"string","enum":["featured","price-asc","price-desc","avg-review","newest","best-sellers","relevance","price-low-to-high","price-high-to-low","avg-customer-review","newest-arrivals"]},"includeSponsored":{"type":"boolean"},"minRating":{"type":"string","enum":["4.5","4","3.5","3","2","1"]},"minPrice":{"type":"integer","min":0},"maxPrice":{"type":"integer","min":0},"primeOnly":{"type":"boolean"},"zipCode":{"type":"string"},"countryCode":{"type":"string"},"maxProductVariantsAsSeparateResults":{"type":"integer","min":0},"outputFormat":{"type":"string"},"proxyConfiguration":{"type":"object"},"maxSearchPagesPerStartUrl":{"type":"integer","min":1},"maxConcurrency":{"type":"integer","min":1,"max":32},"language":{"type":"string"},"scrapeProductVariantPrices":{"type":"boolean"},"useCaptchaSolver":{"type":"boolean"},"proxyCountry":{"type":"string"},"locationDeliverableRoutes":{"type":"array"}},"deepmine/facebook-comments-scraper":{"startUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"includeNestedComments":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"viewOption":{"type":"string"},"onlyCommentsNewerThan":{"type":"string"},"onlyCommentsOlderThan":{"type":"string"},"proxyConfiguration":{"type":"object"},"residentialFallback":{"type":"boolean"},"postUrls":{"type":"array"},"targetComments":{"type":"integer","min":-1},"orderingMode":{"type":"string"},"includeReplies":{"type":"boolean"},"proxyUrls":{"type":"array"}},"deepmine/facebook-posts-scraper":{"startUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"captionText":{"type":"boolean"},"onlyPostsNewerThan":{"type":"string"},"onlyPostsOlderThan":{"type":"string"},"searchQueries":{"type":"array"},"searchSortBy":{"type":"string","enum":["top","recent"]},"searchLocation":{"type":"string"},"includeComments":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1},"viewOption":{"type":"string","enum":["RANKED_UNFILTERED","RANKED_THREADED","RECENT_ACTIVITY"]},"includeNestedComments":{"type":"boolean"},"onlyCommentsNewerThan":{"type":"string"},"apifyCompatible":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"residentialFallback":{"type":"boolean"}},"deepmine/google-maps-reviews-scraper":{"startUrls":{"type":"array"},"placeIds":{"type":"array"},"maxReviews":{"type":"integer","min":0},"reviewsSort":{"type":"string"},"reviewsStartDate":{"type":"string"},"reviewsEndDate":{"type":"string"},"reviewsFilterString":{"type":"string"},"reviewsMaxStars":{"type":"integer","min":0,"max":5},"reviewsMinStars":{"type":"integer","min":0,"max":5},"searchStringsArray":{"type":"array"},"locationQuery":{"type":"string"},"maxCrawledPlacesPerSearch":{"type":"integer","min":0},"reviewsOrigin":{"type":"string","enum":["all","google"]},"personalData":{"type":"boolean"},"language":{"type":"string"},"proxyConfiguration":{"type":"object"}},"deepmine/google-maps-scraper":{"searchStringsArray":{"type":"array"},"locationQuery":{"type":"string"},"maxCrawledPlacesPerSearch":{"type":"integer","min":0},"scrapeContacts":{"type":"boolean"},"scrapePlaceDetailPage":{"type":"boolean"},"language":{"type":"string"},"languages":{"type":"array"},"categoryFilterWords":{"type":"array"},"searchMatching":{"type":"string","enum":["all","only_includes","only_exact"]},"placeMinimumStars":{"type":"string","enum":["","two","twoAndHalf","three","threeAndHalf","four","fourAndHalf"]},"website":{"type":"string","enum":["allPlaces","withWebsite","withoutWebsite"]},"skipClosedPlaces":{"type":"boolean"},"categoryIds":{"type":"array"},"openNow":{"type":"boolean"},"priceLevels":{"type":"array"},"minPricePerPerson":{"type":"number","min":0},"maxPricePerPerson":{"type":"number","min":0},"onlyWithEmail":{"type":"boolean"},"onlyWithPhone":{"type":"boolean"},"enrichSocialProfiles":{"type":"boolean"},"verifyEmails":{"type":"boolean"},"companies":{"type":"array"},"maxResultsPerCompany":{"type":"integer","min":1},"minMatchScore":{"type":"number","min":0,"max":1},"startUrls":{"type":"array"},"placeIds":{"type":"array"},"countryCode":{"type":"string"},"city":{"type":"string"},"state":{"type":"string"},"county":{"type":"string"},"postalCode":{"type":"string"},"customGeolocation":{"type":"object"},"maxReviews":{"type":"integer","min":0},"reviewsSort":{"type":"string"},"reviewsStartDate":{"type":"string"},"reviewsEndDate":{"type":"string"},"reviewsFilterString":{"type":"string"},"reviewsOrigin":{"type":"string","enum":["all","google"]},"maxImages":{"type":"integer","min":0},"photosPerCategory":{"type":"integer","min":0,"max":10},"scrapeReviewsPersonalData":{"type":"boolean"},"includeRagMarkdown":{"type":"boolean"},"monitorMode":{"type":"boolean"},"onlyNewReviews":{"type":"boolean"},"monitorStateStore":{"type":"string"},"proxyConfiguration":{"type":"object"},"coverageMode":{"type":"string","enum":["standard","exhaustive"]}},"deepmine/google-search-scraper":{"queries":{"type":"array"},"maxPagesPerQuery":{"type":"integer","min":1},"maxResults":{"type":"integer","min":1},"site":{"type":"string"},"exactTerms":{"type":"string"},"excludeTerms":{"type":"string"},"fileType":{"type":"string"},"dateRange":{"type":"string"},"tbs":{"type":"string"},"includeUnfilteredResults":{"type":"boolean"},"countryCode":{"type":"string"},"languageCode":{"type":"string"},"pageType":{"type":"string","enum":["basic","full"]},"mobileResults":{"type":"boolean"},"resultsPerPage":{"type":"integer","min":1,"max":100},"uule":{"type":"string"},"includeAiOverview":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"maxConcurrency":{"type":"integer","min":1,"max":16}},"deepmine/instagram-profile-scraper":{"usernames":{"type":"array"},"includeLatestPosts":{"type":"boolean"},"includeReels":{"type":"boolean"},"maxResults":{"type":"integer","min":1},"includeStats":{"type":"boolean"},"includeAboutSection":{"type":"boolean"},"mode":{"type":"string"},"includeDetails":{"type":"boolean"},"includeProfileRecord":{"type":"boolean"},"includeVideoViews":{"type":"boolean"},"includeCompatibilityKeys":{"type":"boolean"},"includeContactDetails":{"type":"boolean"},"proxyConfiguration":{"type":"object"}},"deepmine/instagram-reels-search":{"keywords":{"type":"array"},"profiles":{"type":"array"},"reelUrls":{"type":"array"},"includeTranscript":{"type":"boolean"},"maxReelsPerProfile":{"type":"integer","min":1,"max":100000},"maxResultsPerKeyword":{"type":"integer","min":1},"sortBy":{"type":"string"},"includeRelatedTopics":{"type":"boolean"},"requireKeywordMatch":{"type":"boolean"},"includeDetails":{"type":"boolean"},"includeComments":{"type":"boolean"},"onlyPostsNewerThan":{"type":"string"},"skipPinnedPosts":{"type":"boolean"},"maxAgeDays":{"type":"integer","min":1,"max":36500},"minPlays":{"type":"integer","min":0},"minLikes":{"type":"integer","min":0},"minComments":{"type":"integer","min":0},"searchCreatorReels":{"type":"boolean"},"historyStore":{"type":"string"},"onlyNew":{"type":"boolean"},"maxResults":{"type":"integer","min":1},"includeVideoUrl":{"type":"boolean"},"keywordMatchMode":{"type":"string","enum":["smart","exact"]},"outputFormat":{"type":"string"},"query":{"type":"string"},"queries":{"type":"array"},"username":{"type":["string","array"]},"usernames":{"type":"array"},"directUrls":{"type":"array"},"proxyConfiguration":{"type":"object"}},"deepmine/instagram-scraper":{"resultsType":{"type":"string"},"directUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"onlyPostsNewerThan":{"type":"string"},"usernames":{"type":"array"},"hashtags":{"type":"array"},"search":{"type":"string"},"searchType":{"type":"string","enum":["hashtag","user","profile","place"]},"skipPinnedPosts":{"type":"boolean"},"sortCommentsBy":{"type":"string","enum":["NEWEST_FIRST","MOST_LIKED"]},"maxResults":{"type":"integer","min":1},"includeNestedComments":{"type":"boolean"},"includeTranscript":{"type":"boolean"},"addParentData":{"type":"boolean"},"searchLimit":{"type":"integer","min":1},"proxyConfiguration":{"type":"object"}},"deepmine/linkedin-jobs-search":{"searchUrls":{"type":"array"},"keywords":{"type":"string"},"location":{"type":"string"},"postedWithin":{"type":"string","enum":["pastHour","past24Hours","pastWeek","pastMonth","anyTime"]},"maxResults":{"type":"integer","min":1},"maxTotalResults":{"type":"integer","min":0},"includeDetails":{"type":"boolean"},"fastMode":{"type":"boolean"},"includeCompanyDetails":{"type":"boolean"},"sortBy":{"type":"string","enum":["relevance","newest","relevant","recent"]},"employmentTypes":{"type":"array","itemsEnum":["Full-time","Part-time","Contract","Temporary","Internship","Volunteer","Other"]},"experienceLevels":{"type":"array","itemsEnum":["Internship","Entry level","Associate","Mid-Senior level","Director","Executive","Not Applicable","1","2","3","4","5","6"]},"workplaceTypes":{"type":"array","itemsEnum":["On-site","Hybrid","Remote"]},"industries":{"type":"array"},"minSalary":{"type":"string"},"requireSalary":{"type":"boolean"},"requireJobPoster":{"type":"boolean"},"excludeStaffingAgencies":{"type":"boolean"},"easyApply":{"type":"boolean"},"under10Applicants":{"type":"boolean"},"distance":{"type":"integer","min":0,"max":100},"titleIncludes":{"type":"array"},"titleExcludes":{"type":"array"},"excludeCompanies":{"type":"array"},"moreKeywords":{"type":"array"},"moreLocations":{"type":"array"},"companies":{"type":"array"},"companyUrls":{"type":"array"},"jobUrls":{"type":"array"},"includeHtml":{"type":"boolean"},"includeSimilarJobs":{"type":"boolean"},"matchKeywords":{"type":"array"},"skipJobIds":{"type":"array"},"monitorName":{"type":"string"},"monitorFirstRun":{"type":"string","enum":["deliver","baseline"]},"geoId":{"type":"string"},"outputCompatibility":{"type":"string","enum":["auto","native","curious_coder","valig","bebity","kaix"]},"proxyConfiguration":{"type":"object"}},"deepmine/meta-ad-library":{"startUrls":{"type":"array"},"searchQueries":{"type":"array"},"advertisers":{"type":"array"},"country":{"type":"string"},"maxAdsPerQuery":{"type":"integer","min":0},"includeAdDetails":{"type":"boolean"},"enrichStores":{"type":"boolean"},"onlyNewAds":{"type":"boolean"},"includeAboutPage":{"type":"boolean"},"includeTotalActiveAds":{"type":"boolean"},"onlyTotal":{"type":"boolean"},"adIds":{"type":"array"},"sortBy":{"type":"string"},"activeStatus":{"type":"string"},"mediaType":{"type":"string"},"adType":{"type":"string"},"countries":{"type":"array"},"contentLanguages":{"type":"array"},"publisherPlatforms":{"type":"array","itemsEnum":["facebook","instagram","messenger","audience_network","threads","whatsapp"]},"exactPhrase":{"type":"boolean"},"dateFrom":{"type":"string"},"dateTo":{"type":"string"},"outputFormat":{"type":"string"},"proxyConfiguration":{"type":"object"},"monitorHistoryStore":{"type":"string"}},"deepmine/reddit-api":{"startUrls":{"type":"array"},"searches":{"type":"array"},"searchType":{"type":"string","enum":["posts","comments","communities","users"]},"includeComments":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1,"max":100000},"maxItemsPerSource":{"type":"integer","min":1,"max":100000},"maxResults":{"type":"integer","min":1,"max":10000000},"subreddits":{"type":"array"},"sort":{"type":"string"},"time":{"type":"string","enum":["hour","day","week","month","year","all"]},"users":{"type":"array"},"userContent":{"type":"array","itemsEnum":["profile","posts","comments"]},"searchSort":{"type":"string","enum":["relevance","new","top","comments","hot"]},"searchTime":{"type":"string","enum":["hour","day","week","month","year","all"]},"withinSubreddit":{"type":"string"},"matchMode":{"type":"string","enum":["any","all","phrase"]},"maximizeCoverage":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"minScore":{"type":"integer","min":-100000,"max":10000000},"includeNSFW":{"type":"boolean"},"commentDepth":{"type":"integer","min":1,"max":10},"commentSort":{"type":"string","enum":["confidence","top","new","controversial","old","qa"]},"includeCommunityRules":{"type":"boolean"},"outputFormat":{"type":"string","enum":["json","rag_markdown"]},"proxyConfiguration":{"type":"object"}},"deepmine/reddit-scraper":{"startUrls":{"type":"array"},"searches":{"type":"array"},"maxResults":{"type":"integer","min":1},"maxItemsPerSource":{"type":"integer","min":1,"max":100000},"includeComments":{"type":"boolean"},"subreddits":{"type":"array"},"sort":{"type":"string","enum":["","hot","new","top","rising","controversial","relevance","comments"]},"time":{"type":"string","enum":["hour","day","week","month","year","all"]},"users":{"type":"array"},"userContent":{"type":"array","itemsEnum":["profile","posts","comments"]},"searchType":{"type":"string","enum":["posts","comments","communities","users","media"]},"searchSort":{"type":"string","enum":["relevance","new","top","comments","hot"]},"searchTime":{"type":"string","enum":["hour","day","week","month","year","all"]},"withinSubreddit":{"type":"string"},"matchMode":{"type":"string","enum":["any","all","phrase"]},"maximizeCoverage":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1,"max":100000},"commentDepth":{"type":"integer","min":1,"max":10},"commentSort":{"type":"string","enum":["confidence","top","new","controversial","old","qa","best"]},"nestedComments":{"type":"boolean"},"commentContextMode":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"onlyCommentsNewerThan":{"type":"string"},"minScore":{"type":"integer","min":-100000,"max":10000000},"includeNSFW":{"type":"boolean"},"flair":{"type":"string"},"minComments":{"type":"integer","min":0},"maxNumComments":{"type":"integer","min":0},"moderatorsOnly":{"type":"boolean"},"filterKeywords":{"type":"array"},"excludeKeywords":{"type":"array"},"filterKeywordMode":{"type":"string","enum":["any","all","titleOnly","exactPhrase"]},"includeSentiment":{"type":"boolean"},"includeLeadIntent":{"type":"boolean"},"fastMode":{"type":"boolean"},"monitorMode":{"type":"boolean"},"onlyNewPosts":{"type":"boolean"},"outputFormat":{"type":"string","enum":["standard","rag_markdown","default","jsonl-finetune","auto","native","trudax","rag-markdown"]},"includeCommunityRules":{"type":"boolean"},"includeCommunityInfo":{"type":"boolean"},"proxyConfiguration":{"type":"object"}},"deepmine/tiktok-comments-scraper":{"videos":{"type":"array"},"maxCommentsPerVideo":{"type":"integer","min":1},"includeReplies":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"commenterProfiles":{"type":"boolean"},"profiles":{"type":"array"},"videosPerProfile":{"type":"integer","min":1},"profileSorting":{"type":"string","enum":["latest","popular","oldest"]},"profileSections":{"type":"array","itemsEnum":["videos","reposts"]},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"excludePinnedPosts":{"type":"boolean"},"hashtags":{"type":"array"},"videosPerHashtag":{"type":"integer","min":1},"maxItems":{"type":"integer","min":0},"proxyConfiguration":{"type":"object"},"outputFormat":{"type":"string"}},"deepmine/tiktok-scraper":{"startUrls":{"type":"array"},"hashtags":{"type":"array"},"profiles":{"type":"array"},"searchQueries":{"type":"array"},"searchType":{"type":"string"},"maxProfilesPerQuery":{"type":"integer","min":0},"resultsPerInput":{"type":"integer","min":1},"includeSubtitles":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"sortOrder":{"type":"string","enum":["relevance","mostRecent","mostViews","mostLikes"]},"datePosted":{"type":"string"},"profileSorting":{"type":"string","enum":["latest","popular","oldest"]},"profileSections":{"type":"array","itemsEnum":["videos","reposts","stories"]},"excludePinnedPosts":{"type":"boolean"},"minLikes":{"type":"integer","min":0},"maxLikes":{"type":"integer","min":0},"minPlays":{"type":"integer","min":0},"maxPlays":{"type":"integer","min":0},"maxPostsPerAuthor":{"type":"integer","min":0},"uniqueAuthors":{"type":"boolean"},"maxCommentsPerVideo":{"type":"integer","min":0,"max":500},"includeReplies":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"scrapeAdditionalAuthorMeta":{"type":"boolean"},"includeVideoCountry":{"type":"boolean"},"onlyNewVideos":{"type":"boolean"},"monitorStateStore":{"type":"string"},"monitorKey":{"type":"string"},"monitorMode":{"type":"boolean"},"continueFromLastRun":{"type":"boolean"},"outputFormat":{"type":"string"},"includeRagMarkdown":{"type":"boolean"},"fields":{"type":"array"},"shouldDownloadVideos":{"type":"boolean"},"shouldDownloadCovers":{"type":"boolean"},"shouldDownloadSlideshowImages":{"type":"boolean"},"videoKvStoreIdOrName":{"type":"string"},"extractSubtitles":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"proxyCountryCode":{"type":"string"}},"deepmine/tiktok-search-api":{"keywords":{"type":"array"},"searchMode":{"type":"string"},"videoUrls":{"type":"array"},"hashtags":{"type":"array"},"musicIds":{"type":"array"},"soundUrls":{"type":"array"},"expandRelated":{"type":"boolean"},"commentsPerPost":{"type":"integer","min":0,"max":100},"includeAuthorProfile":{"type":"boolean"},"exactHashtagOnly":{"type":"boolean"},"expandRelatedSearches":{"type":"boolean"},"maxVideosPerKeyword":{"type":"integer","min":1},"sortOrder":{"type":"string"},"datePosted":{"type":"string"},"includePhotoPosts":{"type":"boolean"},"includeTranscripts":{"type":"boolean"},"transcriptLanguage":{"type":"string"},"uniqueAuthors":{"type":"boolean"},"maxVideosPerAuthor":{"type":"integer","min":1},"maxVideosTotal":{"type":"integer","min":1},"minLikes":{"type":"integer","min":0},"maxLikes":{"type":"integer","min":0},"minPlays":{"type":"integer","min":0},"maxPlays":{"type":"integer","min":0},"minComments":{"type":"integer","min":0},"maxComments":{"type":"integer","min":0},"minShares":{"type":"integer","min":0},"maxShares":{"type":"integer","min":0},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"outputFormat":{"type":"string"},"includeRagMarkdown":{"type":"boolean"}},"deepmine/youtube-scraper":{"startUrls":{"type":"array"},"searchQueries":{"type":"array"},"maxResults":{"type":"integer","min":0},"maxResultsShorts":{"type":"integer","min":0},"maxResultStreams":{"type":"integer","min":0},"fastMode":{"type":"boolean"},"exactComments":{"type":"boolean"},"oldestPostDate":{"type":"string"},"newestPostDate":{"type":"string"},"language":{"type":"string"},"country":{"type":"string"},"sortVideosBy":{"type":"string","enum":["NEWEST","POPULAR","OLDEST"]},"sortingOrder":{"type":"string","enum":["relevance","date","views","rating"]},"dateFilter":{"type":"string","enum":["hour","today","week","month","year"]},"lengthFilter":{"type":"string","enum":["under4","between420","plus20"]},"videoType":{"type":"string"},"searchFeatures":{"type":"array","itemsEnum":["isLive","is4K","isHD","hasSubtitles","hasCC","is360","isVR180","is3D","isHDR","hasLocation","isBought"]},"channels":{"type":"array"},"sortChannelShortsBy":{"type":"string"},"subtitlesMode":{"type":"string","enum":["NONE","ALWAYS_SUBTITLES"]},"subtitlesLanguage":{"type":"string"},"subtitlesFormat":{"type":"string","enum":["srt","vtt","xml","plaintext"]},"preferAutoGeneratedSubtitles":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"aiVideoDescription":{"type":"boolean"},"aiVideoSummary":{"type":"boolean"},"saveSubsToKVS":{"type":"boolean"},"outputFormat":{"type":"string","enum":["json","rag_markdown"]}},"deepmine/youtube-transcript-scraper":{"urls":{"type":"array"},"searchQueries":{"type":"array"},"maxVideos":{"type":"integer","min":1,"max":10000},"languages":{"type":"array"},"translation":{"type":"string","enum":["machine","youtube","none"]},"outputFormat":{"type":"string"},"captionType":{"type":"string"},"searchShortsOnly":{"type":"boolean"},"publishedAfter":{"type":"string"},"publishedBefore":{"type":"string"},"includeEngagement":{"type":"boolean"},"includeWordTimings":{"type":"boolean"},"maxConcurrency":{"type":"integer","min":1,"max":32},"proxyConfiguration":{"type":"object"}}},"schemasChecked":"Live default builds read on 2026-12-25"}''')
# END PAIRS

VERSION = PAIRS.get("version", "0.0.0")

_MISSING = object()  # a path that is not in the row (None is a real null value)

# ----------------------------------------------------------------------------------------------- small helpers


def _is_obj(v):
    return isinstance(v, dict)


def _canon(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def _clone(v):
    return copy.deepcopy(v)


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _meaningful(v):
    if v is _MISSING or v is None or v == "" or v is False:
        return False
    if _is_num(v) and v == 0:
        return False
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return True


def _as_list(v):
    if v is _MISSING or v is None:
        return []
    return v if isinstance(v, list) else [v]


def _append_unique(items, extra):
    seen = {_canon(x) for x in items}
    for x in extra:
        key = _canon(x)
        if key not in seen:
            seen.add(key)
            items.append(x)
    return items


def get_path(obj, path):
    cur = obj
    for part in path.split("."):
        if not _is_obj(cur) or part not in cur:
            return _MISSING
        cur = cur[part]
    return cur


def _has_path(obj, path):
    return get_path(obj, path) is not _MISSING


def _set_path(obj, path, value):
    parts = path.split(".")
    cur = obj
    for part in parts[:-1]:
        if part not in cur:
            cur[part] = {}
        elif not _is_obj(cur[part]):
            return False
        cur = cur[part]
    cur[parts[-1]] = value
    return True


def _floor_half(x):
    return math.floor(x + 0.5)


def _first_set(*values):
    for v in values:
        if v is not _MISSING and v is not None:
            return v
    return _MISSING


# ------------------------------------------------------------------------------------------------------ dates

_ISO_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?)?\s*(Z|[+-]\d{2}:?\d{2})?$", re.I
)


def iso_to_ms(text):
    """Milliseconds since 1970 for an ISO 8601 date or date-time (no zone means UTC), or None."""
    if not isinstance(text, str):
        return None
    m = _ISO_RE.match(text.strip())
    if not m:
        return None
    y, mo, d, h, mi, s, frac, zone = m.groups()
    if int(y) < 1000 or not (1 <= int(mo) <= 12 and 1 <= int(d) <= 31):
        return None
    try:
        ms = calendar.timegm((int(y), int(mo), int(d), int(h or 0), int(mi or 0), int(s or 0), 0, 0, 0)) * 1000
    except (ValueError, OverflowError):
        return None
    ms += int(((frac or "") + "000")[:3])
    zone = zone or "Z"
    if zone.upper() != "Z":
        sign = -1 if zone[0] == "-" else 1
        digits = zone[1:].replace(":", "")
        ms -= sign * (int(digits[:2]) * 60 + int(digits[2:4])) * 60000
    return ms


def ms_to_iso(ms, millis=True):
    """ISO text for a millisecond time: 2026-02-11T12:35:54.000Z (millis) or 2026-02-11T12:35:54Z."""
    secs, milli = divmod(int(ms), 1000)
    tm = time.gmtime(secs)
    base = "%04d-%02d-%02dT%02d:%02d:%02d" % (tm.tm_year, tm.tm_mon, tm.tm_mday, tm.tm_hour, tm.tm_min, tm.tm_sec)
    return "%s.%03dZ" % (base, milli) if millis else base + "Z"


# ---------------------------------------------------------------------------------------------------- money

_SYMBOLS = {
    "USD": "$", "CAD": "$", "AUD": "$", "MXN": "$", "EUR": "€", "GBP": "£", "JPY": "¥", "INR": "₹", "BRL": "R$",
    "SGD": "S$", "SEK": "kr", "PLN": "zł", "TRY": "₺", "AED": "AED", "SAR": "SAR", "EGP": "EGP", "ZAR": "R",
}
_CODES = {"$": "USD", "€": "EUR", "£": "GBP", "¥": "JPY", "₹": "INR", "R$": "BRL", "S$": "SGD", "kr": "SEK",
          "zł": "PLN", "₺": "TRY", "R": "ZAR"}


def _money_text(v, o=None, row=None):
    if v is _MISSING:
        return _MISSING
    if not _is_obj(v) or not _is_num(v.get("value")):
        return None
    cents = _floor_half(v["value"] * 100)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    symbol = "" if v.get("currency") is None else str(v.get("currency"))
    return "%s%s%d.%02d" % (sign, symbol, cents // 100, cents % 100)


# ------------------------------------------------------------------------------------------------ transforms


def _map_keys(item, mapping, reverse):
    if not _is_obj(item):
        return item
    out = {}
    for theirs, ours in mapping.items():
        src, dst = (theirs, ours) if reverse else (ours, theirs)
        if src in item:
            out[dst] = item[src]
    return out


def _iso_millis_fwd(v, o=None, row=None):
    ms = iso_to_ms(v)
    return v if ms is None else ms_to_iso(ms, True)


def _iso_millis_rev(v, o=None):
    ms = iso_to_ms(v)
    return v if ms is None else ms_to_iso(ms, False)


def _iso_epoch_fwd(v, o=None, row=None):
    ms = iso_to_ms(v)
    return None if ms is None else ms // 1000


def _iso_epoch_rev(v, o=None):
    return ms_to_iso(v * 1000, False) if _is_num(v) else None


def _date_only_fwd(v, o=None, row=None):
    ms = iso_to_ms(v)
    return v if ms is None else ms_to_iso(ms, True)[:10]


def _date_only_rev(v, o=None):
    ms = iso_to_ms(v)
    return v if ms is None else ms_to_iso(ms, True)


def _first_of_list(v, o=None, row=None):
    if isinstance(v, list):
        return v[0] if v else _MISSING
    return v


def _url_objects_fwd(v, o=None, row=None):
    out = []
    for u in _as_list(v):
        if isinstance(u, str):
            u = {"url": u.strip()}
        if _is_obj(u) and u.get("url"):
            out.append(u)
    return out


def _url_objects_rev(v, o=None):
    out = []
    for u in _as_list(v):
        if _is_obj(u):
            u = u.get("url")
        if isinstance(u, str) and u:
            out.append(u)
    return out


def _lines_fwd(v, o=None, row=None):
    out = []
    for q in _as_list(v):
        parts = re.split(r"\r?\n", q) if isinstance(q, str) else [str(q)]
        out.extend(p.strip() for p in parts if p.strip())
    return out


def _lines_rev(v, o=None):
    return "\n".join(str(x) for x in _as_list(v))


def _qdr_fwd(v, o=None, row=None):
    if isinstance(v, str) and re.fullmatch(r"[hdwmy]\d*", v.strip()):
        return "qdr:" + v.strip()
    return _MISSING


def _qdr_rev(v, o=None):
    if isinstance(v, str) and re.fullmatch(r"qdr:[hdwmy]\d*", v):
        return v[4:]
    return _MISSING


_IG_TYPES = {"reel": "Video", "video": "Video", "clips": "Video", "image": "Image", "photo": "Image",
             "carousel": "Sidecar", "sidecar": "Sidecar", "album": "Sidecar"}
_IG_BACK = {"Video": "reel", "Image": "image", "Sidecar": "carousel"}


def _ig_type_fwd(v, o=None, row=None):
    return _IG_TYPES.get(v.lower(), v) if isinstance(v, str) else v


def _tiktok_url_fwd(v, o=None, row=None):
    if isinstance(v, str) and v:
        return "https://www.tiktok.com/@" + re.sub(r"^@", "", v)
    return None


def _tiktok_url_rev(v, o=None):
    if isinstance(v, str):
        return re.sub(r"[/?#].*$", "", re.sub(r"^https?://(www\.)?tiktok\.com/@", "", v))
    return v


def _prefix_at_fwd(v, o=None, row=None):
    if v is None:
        return []
    return ["@" + u if isinstance(u, str) and not u.startswith("@") else u for u in _as_list(v)]


def _prefix_at_rev(v, o=None):
    return [re.sub(r"^@", "", u) if isinstance(u, str) else u for u in _as_list(v)]


def _g(item, key):
    return item.get(key) if _is_obj(item) else None


def _cw_subs_fwd(v, o=None, row=None):
    return [{
        "language": _g(t, "language"),
        "downloadLink": _g(t, "downloadLink"),
        "tiktokLink": _g(t, "downloadLink"),
        "source": {"Auto": "ASR", "Translated": "MT"}.get(_g(t, "source")),
    } for t in _as_list(v)]


def _cw_subs_rev(v, o=None):
    out = []
    for t in _as_list(v):
        link = _g(t, "downloadLink")
        out.append({
            "language": _g(t, "language"),
            "source": {"ASR": "Auto", "MT": "Translated"}.get(_g(t, "source")),
            "downloadLink": link if link is not None else _g(t, "tiktokLink"),
        })
    return out


def _cw_mentions_fwd(v, o=None, row=None):
    return [{"id": _g(u, "userId"), "name": _g(u, "username"), "profileUrl": _g(u, "profileUrl"),
             "secUid": _g(u, "secUid")} for u in _as_list(v)]


def _cw_mentions_rev(v, o=None):
    return [{"userId": _g(u, "id"), "username": _g(u, "name"), "profileUrl": _g(u, "profileUrl"),
             "secUid": _g(u, "secUid")} for u in _as_list(v)]


def _salary_fwd(v, o=None, row=None):
    if isinstance(v, str) and v.strip():
        return [s.strip() for s in v.split(" - ") if s.strip()]
    return []


def _parse_json_fwd(v, o=None, row=None):
    if not isinstance(v, str):
        return v
    try:
        return json.loads(v)
    except ValueError:
        return None


def _money_fwd(row, o, _row=None):
    value = row.get(o["value"], _MISSING)
    if value is _MISSING:
        return _MISSING
    if value is None:
        return None
    code = row.get(o["currency"])
    return {"value": value, "currency": _SYMBOLS.get(code, code) if isinstance(code, str) else None}


def _serp_query_fwd(row, o=None, _row=None):
    if "searchQuery" not in row:
        return _MISSING
    cc = row.get("countryCode")
    return {
        "term": row["searchQuery"],
        "url": row.get("searchUrl"),
        "device": "DESKTOP",
        "page": row["page"] if row.get("page") is not None else 1,
        "type": "SEARCH",
        "domain": "google.com",
        "countryCode": cc.upper() if isinstance(cc, str) else None,
        "languageCode": row.get("languageCode"),
        "locationUule": None,
    }


def _num_text(v):
    """A number as plain text the way JSON writes it: 1.5 stays "1.5", 2 stays "2"."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float) and math.isfinite(v):
        return str(int(v)) if v.is_integer() else repr(v)
    return v if isinstance(v, str) else None


def _text_num(v):
    if _is_num(v):
        return v
    if isinstance(v, str) and v.strip():
        try:
            n = float(v)
        except ValueError:
            return None
        if not math.isfinite(n):
            return None
        return int(n) if re.fullmatch(r"\s*-?\d+\s*", v) else n
    return None


def _any_true_fwd(v, o=None, row=None):
    if _is_obj(v):
        return any(x is True for x in v.values())
    return v is True


def _any_true_rev(v, o=None):
    if v is True:
        return {"facebooks": True, "instagrams": True, "youtubes": True, "tiktoks": True, "twitters": True}
    return _MISSING


def _pinto_fwd(v, o=None, row=None):
    if not isinstance(v, list):
        return v
    return [{"start": _num_text(s.get("start")), "dur": _num_text(_first_set(s.get("duration"), s.get("dur"))),
             "text": s.get("text")} for s in v if _is_obj(s)]


def _pinto_rev(v, o=None):
    if not isinstance(v, list):
        return v
    return [{"start": _text_num(s.get("start")), "duration": _text_num(s.get("dur")), "text": s.get("text")}
            for s in v if _is_obj(s)]


def _t(fwd, rev=None, row=False):
    return {"fwd": fwd, "rev": rev, "row": row}


_T = {
    "identity": _t(lambda v, o=None, r=None: v, lambda v, o=None: v),
    "nullToList": _t(lambda v, o=None, r=None: [] if v is None else v, lambda v, o=None: v),
    "nullToEmpty": _t(lambda v, o=None, r=None: "" if v is None else v, lambda v, o=None: v),
    "emptyList": _t(lambda v, o=None, r=None: []),
    "toList": _t(lambda v, o=None, r=None: None if v is None else _as_list(v), lambda v, o=None: v),
    "firstOfList": _t(_first_of_list, lambda v, o=None: None if v is None else [v]),
    "isTrue": _t(lambda v, o=None, r=None: v is True, lambda v, o=None: v),
    "alwaysTrue": _t(lambda v, o=None, r=None: True),
    "lower": _t(lambda v, o=None, r=None: v.lower() if isinstance(v, str) else v, lambda v, o=None: v),
    "toText": _t(lambda v, o=None, r=None: str(v) if _is_num(v) else v,
                 lambda v, o=None: int(v) if isinstance(v, str) and re.fullmatch(r"\d+", v) else v),
    "urlObjects": _t(_url_objects_fwd, _url_objects_rev),
    "linesToList": _t(_lines_fwd, _lines_rev),
    "qdr": _t(_qdr_fwd, _qdr_rev),
    "isoMillis": _t(_iso_millis_fwd, _iso_millis_rev),
    "isoToEpoch": _t(_iso_epoch_fwd, _iso_epoch_rev),
    "dateOnly": _t(_date_only_fwd, _date_only_rev),
    "pctToFraction": _t(lambda v, o=None, r=None: v / 100 if _is_num(v) else None,
                        lambda v, o=None: _floor_half(v * 100) if _is_num(v) else None),
    "igType": _t(_ig_type_fwd, lambda v, o=None: _IG_BACK.get(v, v) if isinstance(v, str) else v),
    "tiktokProfileUrl": _t(_tiktok_url_fwd, _tiktok_url_rev),
    "prefixAt": _t(_prefix_at_fwd, _prefix_at_rev),
    "clockworksSubtitles": _t(_cw_subs_fwd, _cw_subs_rev),
    "clockworksMentions": _t(_cw_mentions_fwd, _cw_mentions_rev),
    "salaryInfo": _t(_salary_fwd, lambda v, o=None: " - ".join(v) if isinstance(v, list) and v else None),
    "applyType": _t(lambda v, o=None, r=None: "EASY_APPLY" if v is True else ("EXTERNAL" if v is False else None),
                    lambda v, o=None: True if v == "EASY_APPLY" else (False if isinstance(v, str) else None)),
    "parseJson": _t(_parse_json_fwd, lambda v, o=None: None if v is None else _canon(v)),
    "asinObjects": _t(lambda v, o=None, r=None: [{"asin": a} if isinstance(a, str) else a for a in v] if isinstance(v, list) else v,
                      lambda v, o=None: [a.get("asin") if _is_obj(a) else a for a in v] if isinstance(v, list) else v),
    "currencyCode": _t(lambda v, o=None, r=None: _CODES.get(v, v) if isinstance(v, str) else v),
    "anyTrue": _t(_any_true_fwd, _any_true_rev),
    "pintoSegments": _t(_pinto_fwd, _pinto_rev),
    "moneyText": _t(_money_text),
    "itemsMap": _t(lambda v, o=None, r=None: [_map_keys(i, o["map"], False) for i in v] if isinstance(v, list) else v,
                   lambda v, o=None: [_map_keys(i, o["map"], True) for i in v] if isinstance(v, list) else v),
    "itemsWrap": _t(lambda v, o=None, r=None: [] if v is None else [{o["key"]: s} if isinstance(s, str) else s for s in _as_list(v)],
                    lambda v, o=None: [i.get(o["key"]) if _is_obj(i) else i for i in _as_list(v)]),
    "money": _t(_money_fwd, None, row=True),
    "serpQuery": _t(_serp_query_fwd, None, row=True),
}


def _transform_of(spec):
    if spec is None:
        return _T["identity"], {}
    name = spec if isinstance(spec, str) else spec["fn"]
    if name not in _T:
        raise ValueError("Unknown transform: %s" % name)
    return _T[name], ({} if isinstance(spec, str) else spec)


# ----------------------------------------------------------------------------------------------- pair lookup


def list_pairs():
    return [{"id": k, "rival": p["rival"], "ours": p["ours"], "targets": p.get("targets") or [p["ours"]]}
            for k, p in PAIRS.get("pairs", {}).items()]


def get_pair(pair_id):
    pairs = PAIRS.get("pairs", {})
    if pair_id not in pairs:
        raise KeyError('Unknown pair "%s". Known pairs: %s' % (pair_id, ", ".join(pairs)))
    return pairs[pair_id]


def _rules_for(pair, target, reverse):
    main = pair["input"].get("rules") or []
    extra = (pair["input"].get("targetRules") or {}).get(target) or [] if target else []
    if target and target not in (pair.get("targets") or [pair["ours"]]):
        raise ValueError("Target %s is not offered for %s. Use one of: %s"
                         % (target, pair["rival"], ", ".join(pair.get("targets") or [pair["ours"]])))
    return (extra, main) if reverse else (main, extra)


# ------------------------------------------------------------------------------------------- input specials

_LI_WORKPLACE = {"1": "On-site", "2": "Remote", "3": "Hybrid"}
_LI_JOB_TYPE = {"F": "Full-time", "P": "Part-time", "C": "Contract", "T": "Temporary", "I": "Internship",
                "V": "Volunteer", "O": "Other"}
_LI_EXPERIENCE = {"1": "Internship", "2": "Entry level", "3": "Associate", "4": "Mid-Senior level",
                  "5": "Director", "6": "Executive"}
_LI_WINDOW = {"r3600": "pastHour", "r86400": "past24Hours", "r604800": "pastWeek", "r2592000": "pastMonth"}


def _invert(m):
    return {v: k for k, v in m.items()}


def _url_param_pairs(items):
    pairs = []
    for item in _as_list(items):
        if isinstance(item, str):
            for part in re.sub(r"^[?&]+", "", item).split("&"):
                if not part:
                    continue
                k, _, v = part.partition("=")
                pairs.append((unquote_plus(k).strip(), unquote_plus(v).strip()))
        elif _is_obj(item):
            name = _first_set(item.get("key", _MISSING), item.get("name", _MISSING))
            if name is not _MISSING and item.get("value") is not None:
                pairs.append((str(name).strip(), str(item["value"]).strip()))
            else:
                for k, v in item.items():
                    if v is not None:
                        pairs.append((k.strip(), str(v).strip()))
    return [(k, v) for k, v in pairs if v != ""]


def _set_if_open(out, key, value, warn, source):
    if key in out and _canon(out[key]) != _canon(value):
        warn(source, "%s was already given, so the value from %s was not used." % (key, source))
        return
    out[key] = value


def _ig_reel_usernames(src, out, warn, reverse, rule=None):
    if reverse:
        names = _as_list(src.pop("profiles", None)) + _as_list(src.pop("reelUrls", None))
        if names:
            out["username"] = names
        return
    if "username" not in src:
        return
    for raw in _as_list(src.pop("username")):
        if not isinstance(raw, str) or not raw.strip():
            continue
        entry = raw.strip()
        key = "reelUrls" if re.search(r"instagram\.com/(reel|reels|p)/", entry, re.I) else "profiles"
        out[key] = _append_unique(list(_as_list(out.get(key))), [entry])


def _replies_switch(src, out, warn, reverse, rule=None):
    if reverse:
        if src.get("includeReplies") is False:
            src["maxRepliesPerComment"] = 0
        src.pop("includeReplies", None)
        return
    n = src.get("maxRepliesPerComment")
    if _is_num(n) and n > 0 and "includeReplies" not in out:
        out["includeReplies"] = True


def _linkedin_urls(src, out, warn, reverse, rule=None):
    if reverse:
        urls = _as_list(src.pop("searchUrls", None)) + _as_list(src.pop("jobUrls", None)) + _as_list(src.pop("companyUrls", None))
        if urls:
            out["urls"] = urls
        return
    if "urls" not in src:
        return
    for url in _url_objects_rev(src.pop("urls")):
        if re.search(r"/jobs/view/|/jobs-guest/|^\d+$", url):
            key = "jobUrls"
        elif "/company/" in url:
            key = "companyUrls"
        else:
            key = "searchUrls"
        out[key] = _append_unique(list(_as_list(out.get(key))), [url])


def _rival_html_on(src, out, warn, reverse, rule=None):
    if reverse:
        if src.get("includeHtml") is True:
            del src["includeHtml"]
        return
    if "includeHtml" not in src and "includeHtml" not in out:
        out["includeHtml"] = True


def _linkedin_url_params(src, out, warn, reverse, rule=None):
    if reverse:
        params = []

        def back(key, table):
            inv = _invert(table)
            vals = [inv[v] for v in _as_list(src.pop(key, None)) if v in inv]
            return vals

        wt = back("workplaceTypes", _LI_WORKPLACE)
        if wt:
            params.append("f_WT=" + ",".join(wt))
        jt = back("employmentTypes", _LI_JOB_TYPE)
        if jt:
            params.append("f_JT=" + ",".join(jt))
        ex = back("experienceLevels", _LI_EXPERIENCE)
        if ex:
            params.append("f_E=" + ",".join(ex))
        if src.pop("sortBy", None) == "newest":
            params.append("sortBy=DD")
        salary = src.pop("minSalary", None)
        if salary is not None:
            params.append("f_SB2=%s" % salary)
        if params:
            out["urlParam"] = params
        return
    if "urlPath" in src:
        path = src.pop("urlPath")
        if isinstance(path, str) and path.strip() and not re.fullmatch(r"/jobs(/search)?/?", path.strip()):
            warn("urlPath", "Only the standard job search is read; %s was not used." % path)
    if "urlParam" not in src:
        return
    pairs = _url_param_pairs(src.pop("urlParam"))

    def codes(v, table):
        return [table[c.strip()] for c in v.split(",") if c.strip() in table]

    def join(key, values):
        if values:
            out[key] = _append_unique(list(_as_list(out.get(key))), values)

    for k, v in pairs:
        if k in ("keywords", "location", "geoId"):
            _set_if_open(out, k, v, warn, "urlParam " + k)
        elif k == "f_TPR":
            if v in _LI_WINDOW:
                _set_if_open(out, "postedWithin", _LI_WINDOW[v], warn, "urlParam f_TPR")
            else:
                warn("urlParam", "f_TPR=%s is not one of LinkedIn's time windows and was not used." % v)
        elif k == "f_WT":
            join("workplaceTypes", codes(v, _LI_WORKPLACE))
        elif k == "f_JT":
            join("employmentTypes", codes(v, _LI_JOB_TYPE))
        elif k == "f_E":
            join("experienceLevels", codes(v, _LI_EXPERIENCE))
        elif k == "f_C":
            join("companies", [s.strip() for s in v.split(",") if s.strip()])
        elif k == "f_SB2":
            _set_if_open(out, "minSalary", v, warn, "urlParam f_SB2")
        elif k == "distance":
            _set_if_open(out, "distance", int(float(v)) if re.fullmatch(r"\d+(\.0)?", v) else v, warn, "urlParam distance")
        elif k == "f_AL":
            if v.lower() == "true":
                _set_if_open(out, "easyApply", True, warn, "urlParam f_AL")
        elif k == "f_EA":
            if v.lower() == "true":
                _set_if_open(out, "under10Applicants", True, warn, "urlParam f_EA")
        elif k == "sortBy":
            s = {"DD": "newest", "R": "relevance"}.get(v.upper())
            if s:
                _set_if_open(out, "sortBy", s, warn, "urlParam sortBy")
        else:
            warn("urlParam", "%s=%s has no equivalent and was not used." % (k, v))


_TRUDAX_FLAGS = [("posts", "searchPosts"), ("comments", "searchComments"), ("communities", "searchCommunities"),
                 ("users", "searchUsers"), ("media", "searchMedia")]


def _trudax_search_type(src, out, warn, reverse, rule=None):
    if reverse:
        if "searchType" not in src:
            return
        kind = src.pop("searchType")
        out["searchPosts"] = kind == "posts"
        flag = dict(_TRUDAX_FLAGS[1:]).get(kind)
        if flag:
            out[flag] = True
        return
    given = any(f in src for _, f in _TRUDAX_FLAGS)
    on = [kind for kind, f in _TRUDAX_FLAGS if (src.get(f) is not False if kind == "posts" else src.get(f) is True)]
    for _, f in _TRUDAX_FLAGS:
        src.pop(f, None)
    if src.get("ignoreStartUrls") is True:
        src.pop("startUrls", None)
    src.pop("ignoreStartUrls", None)
    if not given:
        return
    kinds = on or ["posts"]
    if kinds[0] != "posts" and "searchType" not in out:
        out["searchType"] = kinds[0]
    if len(kinds) > 1:
        warn("searchType", "One kind of search runs at a time: %s was kept. Run again with searchType %s for the rest."
             % (kinds[0], " or ".join(kinds[1:])))


def _trudax_comments(src, out, warn, reverse, rule=None):
    if reverse:
        if "includeComments" not in src:
            return
        on = src.pop("includeComments") is True
        n = src.pop("maxCommentsPerPost", None)
        out["skipComments"] = not on
        if on:
            out["maxComments"] = n if _is_num(n) else 10
        return
    has_skip, has_max = "skipComments" in src, "maxComments" in src
    skip, n = src.pop("skipComments", None), src.pop("maxComments", None)
    if not has_skip and not has_max:
        warn("skipComments", "The old scraper added 10 comments per post by default. Set includeComments to true to get them here.")
        return
    if "includeComments" in out:
        return
    if skip is True or (_is_num(n) and n <= 0):
        out["includeComments"] = False
        return
    out["includeComments"] = True
    out["maxCommentsPerPost"] = min(n if _is_num(n) else 10, 100000)


def _trudax_sort(src, out, warn, reverse, rule=None):
    if reverse:
        if "searchSort" in src:
            if "sort" not in src and "sort" not in out:
                out["sort"] = src["searchSort"]
            del src["searchSort"]
        return
    if "sort" not in src:
        return
    sort = src.pop("sort")
    if not isinstance(sort, str) or not sort:
        return
    searches = len(_as_list(out.get("searches")) + _as_list(src.get("searches"))) > 0
    feeds = len(_as_list(out.get("startUrls")) + _as_list(src.get("startUrls")) + _as_list(src.get("subreddits"))) > 0
    searchable = sort in ("relevance", "hot", "top", "new", "comments")
    if searches and searchable and "searchSort" not in out and "searchSort" not in src:
        out["searchSort"] = sort
    if searches and not searchable and not feeds:
        warn("sort", "Reddit search has no %s order, so the default order is used." % sort)
    if (not searches or feeds) and "sort" not in out:
        out["sort"] = sort


def _search_time_from_time(src, out, warn, reverse, rule=None):
    if reverse:
        if "searchTime" not in src:
            return
        key = (rule or {}).get("timeKey") or "time"
        if "time" not in src and key not in out:
            out[key] = src["searchTime"]
        del src["searchTime"]
        return
    time = _first_set(out.get("time", _MISSING), src.get("time", _MISSING))
    searches = _as_list(out.get("searches")) + _as_list(src.get("searches"))
    if time is not _MISSING and time != "" and searches and "searchTime" not in out and "searchTime" not in src:
        out["searchTime"] = time


def _google_queries(src, out, warn, reverse, rule=None):
    if reverse:
        if "queries" in src:
            out["queries"] = _lines_rev(src.pop("queries"))
        return

    def quote(w):
        return '"%s"' % w if re.search(r"\s", w) and not re.fullmatch(r'".*"', w) else w

    queries = _lines_fwd(src.pop("queries")) if "queries" in src else []
    if src.pop("forceExactMatch", None) is True:
        queries = [q if re.fullmatch(r'".*"', q) else '"%s"' % q for q in queries]
    ops = []
    for key, op in (("wordsInTitle", "intitle"), ("wordsInText", "intext"), ("wordsInUrl", "inurl")):
        for w in _as_list(src.pop(key, None)):
            if isinstance(w, str) and w.strip():
                ops.append("%s:%s" % (op, quote(w.strip())))
    for key, op in (("afterDate", "after"), ("beforeDate", "before")):
        v = src.pop(key, None)
        if not isinstance(v, str) or not v.strip():
            continue
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v.strip()):
            ops.append("%s:%s" % (op, v.strip()))
        else:
            warn(key, "Only a fixed date such as 2026-01-31 can be used here; %s was not used." % v)
    if ops:
        queries = ["%s %s" % (q, " ".join(ops)) for q in queries]
    if queries:
        out["queries"] = _append_unique(list(_as_list(out.get("queries"))), queries)


def _youtube_transcription(src, out, warn, reverse, rule=None):
    if reverse:
        return
    if src.get("transcriptionAndSubtitle") in ("TRANSCRIPTION_AS_FALLBACK", "ALWAYS_TRANSCRIBE"):
        del src["transcriptionAndSubtitle"]
        out["transcriptionAndSubtitle"] = "ALWAYS_SUBTITLES"
        warn("transcriptionAndSubtitle",
             "Speech to text is not offered. YouTube's own subtitles are returned where the video has them.")


def _apify_compatible_on(src, out, warn, reverse, rule=None):
    """Apify Facebook Posts Scraper rows: ask for the same row shape unless the input already decides."""
    if reverse:
        src.pop("apifyCompatible", None)
        return
    if "apifyCompatible" not in src and "apifyCompatible" not in out:
        out["apifyCompatible"] = True


_SPECIALS_IN = {
    "apifyCompatibleOn": _apify_compatible_on,
    "igReelUsernames": _ig_reel_usernames,
    "repliesSwitch": _replies_switch,
    "linkedinUrls": _linkedin_urls,
    "rivalHtmlOn": _rival_html_on,
    "linkedinUrlParams": _linkedin_url_params,
    "trudaxSearchType": _trudax_search_type,
    "trudaxComments": _trudax_comments,
    "trudaxSort": _trudax_sort,
    "searchTimeFromTime": _search_time_from_time,
    "googleQueries": _google_queries,
    "youtubeTranscription": _youtube_transcription,
}

# ------------------------------------------------------------------------------------------- input engine


def _run_rules(rules, src, out, warn, reverse):
    for rule in rules:
        if "special" in rule:
            if rule["special"] not in _SPECIALS_IN:
                raise ValueError("Unknown special: %s" % rule["special"])
            _SPECIALS_IN[rule["special"]](src, out, warn, reverse, rule)
            continue
        if reverse:
            if rule.get("reverse") is False or "drop" in rule:
                continue
            if "pass" in rule:
                k = rule["from"]
                if k in src and k not in out:
                    out[k] = src.pop(k)
                continue
            if rule["to"] not in src:
                continue
            v = src.pop(rule["to"])
            if v is None:
                continue
            if rule.get("transform"):
                t, o = _transform_of(rule["transform"])
                if t["rev"]:
                    v = t["rev"](v, o)
                if v is _MISSING:
                    continue
            if rule.get("map"):
                inv = {}
                for theirs, ours in rule["map"].items():
                    inv.setdefault(_canon(ours), theirs)
                if _canon(v) not in inv:
                    warn(rule["to"], "%s has no equivalent in %s and was left out." % (_canon(v), rule["from"]))
                    continue
                v = inv[_canon(v)]
            if rule["from"] in out:
                continue
            out[rule["from"]] = v
            continue
        k = rule["from"]
        if k not in src:
            continue
        v = src.pop(k)
        if "drop" in rule:
            if _meaningful(v):
                warn(k, rule["drop"])
            continue
        if "pass" in rule:
            if k not in out:
                out[k] = v
            if _meaningful(v):
                warn(k, rule["pass"])
            continue
        if v is None:
            continue
        if rule.get("dropValues") and any(_canon(d) == _canon(v) for d in rule["dropValues"]):
            continue
        given = v
        if rule.get("map"):
            if not isinstance(v, str) or v not in rule["map"]:
                warn(k, "%s has no equivalent and was left out." % _canon(v))
                continue
            v = rule["map"][v]
        if rule.get("transform"):
            t, o = _transform_of(rule["transform"])
            v = t["fwd"](v, o)
            if v is _MISSING:
                if _meaningful(given):
                    warn(k, "%s could not be read and was left out." % _canon(given))
                continue
        bounds = rule.get("bounds")
        if bounds and _is_num(v):
            lo, hi = bounds
            if lo is not None and v < lo:
                warn(k, "%s means no limit there; it was left out so the default applies." % _canon(v))
                continue
            if hi is not None and v > hi:
                warn(k, "%s is above the %s maximum, so %s was used." % (_canon(v), hi, hi))
                v = hi
        to = rule["to"]
        if rule.get("append"):
            out[to] = _append_unique(list(_as_list(out.get(to))), _as_list(v))
        elif to in out:
            if _canon(out[to]) != _canon(v):
                warn(k, "%s was already set, so %s was not used." % (to, k))
        else:
            out[to] = v
    for k, v in src.items():
        if k not in out:
            out[k] = v
    return out


def _is_int(v):
    return (isinstance(v, int) and not isinstance(v, bool)) or (isinstance(v, float) and v.is_integer())


_TYPE_OK = {
    "string": lambda v: isinstance(v, str),
    "integer": _is_int,
    "number": lambda v: _is_num(v) and math.isfinite(v),
    "boolean": lambda v: isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": _is_obj,
}


def _coerce(v, types):
    if "integer" in types and isinstance(v, str) and re.fullmatch(r"-?\d+", v.strip()):
        return int(v.strip())
    if "boolean" in types and v in ("true", "false"):
        return v == "true"
    if "array" in types and (isinstance(v, str) or _is_obj(v)):
        return [v]
    if "string" in types and _is_num(v):
        return _js_number_text(v)
    return _MISSING


def _js_number_text(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def conform_input(target, data, warn=None):
    """Make an input fit the target Actor's declared input schema (types, allowed values, minimum and maximum), so
    Apify never refuses the run before it starts. Anything changed or left out is listed in warnings."""
    warn = warn or (lambda field, reason: None)
    schema = (PAIRS.get("schemas") or {}).get(target)
    if not schema or not _is_obj(data):
        return data
    for k in list(data.keys()):
        s = schema.get(k)
        if not s:
            continue
        v = data[k]
        if v is None:
            del data[k]
            continue
        types = _as_list(s.get("type"))
        if types and not any(t in _TYPE_OK and _TYPE_OK[t](v) for t in types):
            c = _coerce(v, types)
            if c is _MISSING:
                warn(k, "%s is not a valid %s here and was left out." % (_canon(v), " or ".join(types)))
                del data[k]
                continue
            v = c
        if "enum" in s and not any(_canon(e) == _canon(v) for e in s["enum"]):
            warn(k, "%s is not one of %s and was left out." % (_canon(v), ", ".join(_canon(e) for e in s["enum"])))
            del data[k]
            continue
        if "itemsEnum" in s and isinstance(v, list):
            kept = [x for x in v if any(_canon(e) == _canon(x) for e in s["itemsEnum"])]
            if len(kept) != len(v):
                warn(k, "Values other than %s were left out." % ", ".join(_canon(e) for e in s["itemsEnum"]))
            v = kept
        if _is_num(v):
            if "min" in s and v < s["min"]:
                warn(k, "%s is below the minimum of %s and was left out, so the default applies." % (_js_number_text(v), _js_number_text(s["min"])))
                del data[k]
                continue
            if "max" in s and v > s["max"]:
                warn(k, "%s is above the maximum of %s, so %s was used." % (_js_number_text(v), _js_number_text(s["max"]), _js_number_text(s["max"])))
                v = s["max"]
        data[k] = v
    return data


def to_our_input(pair_id, rival_input, target=None):
    """Another Actor's input JSON as this Actor's input. Returns {"input": ..., "warnings": [...]}."""
    pair = get_pair(pair_id)
    warnings = []

    def warn(field, reason):
        warnings.append({"field": field, "reason": reason})

    first, second = _rules_for(pair, target, False)
    result = _run_rules(first, _clone(rival_input or {}), {}, warn, False)
    if second:
        result = _run_rules(second, result, {}, warn, False)
    return {"input": conform_input(target or pair["ours"], result, warn), "warnings": warnings}


def to_rival_input(pair_id, our_input, target=None):
    """This Actor's input JSON as the other Actor's input. Returns {"input": ..., "warnings": [...]}."""
    pair = get_pair(pair_id)
    warnings = []

    def warn(field, reason):
        warnings.append({"field": field, "reason": reason})

    first, second = _rules_for(pair, target, True)
    result = _clone(our_input or {})
    if first:
        result = _run_rules(first, result, {}, warn, True)
    return {"input": _run_rules(second, result, {}, warn, True), "warnings": warnings}


# ------------------------------------------------------------------------------------------ output engine


def _resolve(row, source):
    if source == "*":
        return row
    if isinstance(source, str):
        return get_path(row, source)
    saw_null = False
    for cand in source:
        path, tf = (cand[0], cand[1]) if isinstance(cand, list) else (cand, None)
        v = get_path(row, path)
        if v is _MISSING:
            continue
        if tf:
            t, o = _transform_of(tf)
            v = t["fwd"](v, o, row)
        if v is None:
            saw_null = True
            continue
        return v
    return None if saw_null else _MISSING


def _put(out, path, value, mode):
    if value is _MISSING:
        return
    if mode == "merge" and _has_path(out, path):
        return
    _set_path(out, path, _clone(value))


def _cw_source(row, out, mode, reverse):
    if reverse:
        sh = row.get("searchHashtag")
        if isinstance(row.get("submittedVideoUrl"), str):
            _put(out, "sourceType", "video", mode)
            _put(out, "sourceInput", row["submittedVideoUrl"], mode)
        elif isinstance(row.get("searchQuery"), str):
            _put(out, "sourceType", "search", mode)
            _put(out, "sourceInput", row["searchQuery"], mode)
        elif _is_obj(sh) and isinstance(sh.get("name"), str):
            _put(out, "sourceType", "hashtag", mode)
            _put(out, "sourceInput", sh["name"], mode)
        elif isinstance(row.get("input"), str) and row["input"]:
            _put(out, "sourceInput", row["input"], mode)
        return
    kind = row.get("sourceType") if isinstance(row.get("sourceType"), str) else ""
    label = row.get("sourceInput") if isinstance(row.get("sourceInput"), str) else ""
    if kind == "profile":
        value = label.lstrip("@")
    elif kind == "hashtag":
        value = label.lstrip("#")
    else:
        value = label
    _put(out, "input", value, mode)
    if kind == "search":
        _put(out, "searchQuery", label, mode)
    if kind == "hashtag":
        _put(out, "searchHashtag", {"name": value}, mode)
    if kind == "video":
        _put(out, "submittedVideoUrl", label, mode)


def _cw_slideshow(row, out, mode, reverse):
    if reverse:
        links = row.get("slideshowImageLinks")
        if isinstance(links, list):
            photos = []
            for link in links:
                d = _g(link, "downloadLink")
                photos.append(d if d is not None else _g(link, "tiktokLink"))
            _put(out, "photos", photos, mode)
        return
    if row.get("isPhotoPost") is True and isinstance(row.get("photos"), list):
        _put(out, "slideshowImageLinks", [{"tiktokLink": p, "downloadLink": p} for p in row["photos"]], mode)


def _cw_location(row, out, mode, reverse):
    if reverse:
        m = row.get("locationMeta")
        if not _is_obj(m):
            return
        _put(out, "placeAddress", m.get("address"), mode)
        _put(out, "placeCity", m.get("city"), mode)
        _put(out, "placeName", m.get("locationName"), mode)
        _put(out, "poiId", m.get("locationId"), mode)
        return
    if row.get("poiId") is not None:
        _put(out, "locationMeta", {"address": row.get("placeAddress"), "city": row.get("placeCity"),
                                   "locationName": row.get("placeName"), "locationId": row["poiId"]}, mode)


_SPECIALS_OUT = {"clockworksSource": _cw_source, "clockworksSlideshow": _cw_slideshow,
                 "clockworksLocation": _cw_location}


def to_rival_row(pair_id, row, mode="rival"):
    """One of our rows with the other Actor's column names.

    mode "rival" (default): only the other Actor's columns, in its shapes. mode "merge": our row plus every column
    of the other Actor we can fill; a column our row already has is never replaced.
    """
    pair = get_pair(pair_id)
    if not _is_obj(row):
        return row
    out = _clone(row) if mode == "merge" else {}
    if mode != "merge":
        for k in pair["output"].get("keep") or []:
            if k in row:
                out[k] = _clone(row[k])
    for entry in pair["output"].get("map") or []:
        path, source = entry[0], entry[1]
        tf = entry[2] if len(entry) > 2 else None
        v = _resolve(row, source)
        if v is _MISSING:
            continue
        if tf is not None:
            t, o = _transform_of(tf)
            if t["row"] and source != "*":
                raise ValueError('Transform %s needs "*" as its source' % tf)
            v = t["fwd"](v, o, row)
        _put(out, path, v, mode)
    for name in pair["output"].get("special") or []:
        _SPECIALS_OUT[name](row, out, mode, False)
    return out


def to_rival_rows(pair_id, rows, mode="rival"):
    return [to_rival_row(pair_id, r, mode) for r in _as_list(rows)]


def _reverse_entries(pair):
    entries, claimed = [], set()
    for entry in pair["output"].get("reverse") or []:
        ours, theirs = entry[0], entry[1]
        tf = entry[2] if len(entry) > 2 else None
        if tf is None:
            apply = (lambda v: v)
        else:
            t, o = _transform_of(tf)
            apply = (lambda v, t=t, o=o: t["fwd"](v, o))
        entries.append((ours, theirs, apply))
        claimed.add(ours)
    for entry in pair["output"].get("map") or []:
        theirs, source = entry[0], entry[1]
        tf = entry[2] if len(entry) > 2 else None
        if source == "*":
            continue
        first = source if isinstance(source, str) else next((c for c in source if isinstance(c, str)), None)
        if not first or first in claimed:
            continue
        if tf is None:
            apply = (lambda v: v)
        else:
            t, o = _transform_of(tf)
            if not t["rev"]:
                continue
            apply = (lambda v, t=t, o=o: t["rev"](v, o))
        entries.append((first, theirs, apply))
        claimed.add(first)
    return entries


def to_our_row(pair_id, rival_row, mode="ours"):
    """A row of the other Actor with our column names (to merge old exports with new runs). Modes: ours, merge."""
    pair = get_pair(pair_id)
    if not _is_obj(rival_row):
        return rival_row
    out = _clone(rival_row) if mode == "merge" else {}
    if mode != "merge":
        for k in pair["output"].get("keep") or []:
            if k in rival_row:
                out[k] = _clone(rival_row[k])
    for ours, theirs, apply in _reverse_entries(pair):
        v = get_path(rival_row, theirs)
        if v is _MISSING:
            continue
        _put(out, ours, apply(v), mode)
    for name in pair["output"].get("special") or []:
        _SPECIALS_OUT[name](rival_row, out, mode, True)
    return out


def to_our_rows(pair_id, rows, mode="ours"):
    return [to_our_row(pair_id, r, mode) for r in _as_list(rows)]


# ------------------------------------------------------------------------------- Google results as pages

_GOOGLE = "apify-google-search-scraper"


def _serp_result(row):
    r = to_rival_row(_GOOGLE, row)
    r.pop("searchQuery", None)
    r["productInfo"] = {}
    return r


def to_rival_pages(rows):
    """Our one-row-per-result Google rows grouped the way apify/google-search-scraper stores them."""
    pages, order = {}, []
    for row in _as_list(rows):
        if not _is_obj(row):
            continue
        key = _canon([row.get("searchQuery"), row["page"] if row.get("page") is not None else 1,
                      row.get("countryCode"), row.get("languageCode")])
        if key not in pages:
            details = row.get("peopleAlsoAskDetails")
            if isinstance(details, list):
                paa = [{"question": _g(q, "question"), "answer": _g(q, "snippet"), "url": _g(q, "url"),
                        "title": _g(q, "title"), "date": _g(q, "date")} for q in details]
            else:
                paa = [{"question": q, "answer": None, "url": None, "title": None, "date": None}
                       for q in _as_list(row.get("peopleAlsoAsk"))]
            related = row.get("relatedQueries") if _as_list(row.get("relatedQueries")) else _as_list(row.get("relatedSearches"))
            rel = []
            for q in _as_list(related):
                if _is_obj(q):
                    title = q.get("title") if q.get("title") is not None else q.get("query")
                    rel.append({"title": title, "url": q.get("url")})
                else:
                    rel.append({"title": q, "url": None})
            pages[key] = {
                "searchQuery": _serp_query_fwd(row),
                "resultsTotal": None,
                "relatedQueries": rel,
                "paidResults": [],
                "paidProducts": [],
                "organicResults": [],
                "peopleAlsoAsk": paa,
                "aiOverview": row.get("aiOverview"),
            }
            order.append(key)
        page = pages[key]
        result = _serp_result(row)
        if row.get("isPaid") is True or row.get("type") in ("paid", "ad"):
            result["type"] = "paid"
            page["paidResults"].append(result)
        elif "type" not in row or row.get("type") == "organic":
            page["organicResults"].append(result)
    return [pages[k] for k in order]


def from_rival_pages(pages):
    """apify/google-search-scraper page objects back into our one-row-per-result shape."""
    rows = []
    for page in _as_list(pages):
        if not _is_obj(page):
            continue
        q = page.get("searchQuery") if _is_obj(page.get("searchQuery")) else {}
        cc = q.get("countryCode")
        base = {
            "searchQuery": q.get("term"),
            "countryCode": cc.lower() if isinstance(cc, str) else None,
            "languageCode": q.get("languageCode"),
            "page": q["page"] if q.get("page") is not None else 1,
            "searchUrl": q.get("url"),
        }
        both = [(r, False) for r in _as_list(page.get("organicResults"))] + [(r, True) for r in _as_list(page.get("paidResults"))]
        for r, paid in both:
            if not _is_obj(r):
                continue
            row = dict(base)
            row.update({
                "position": r.get("position"),
                "type": "paid" if paid else "organic",
                "isPaid": paid,
                "title": r.get("title"),
                "url": r.get("url"),
                "displayedUrl": r.get("displayedUrl"),
                "description": r.get("description"),
                "emphasizedKeywords": r.get("emphasizedKeywords"),
                "sitelinks": r.get("siteLinks") if r.get("siteLinks") is not None else [],
                "date": r.get("date"),
            })
            rows.append(row)
    return rows


# ------------------------------------------------------------------------- lookup by the Actor you used before

_ID_RE = re.compile(r"^[A-Za-z0-9]{17}$")


def _actor_key(ref):
    if not isinstance(ref, str):
        return ""
    key = re.sub(r"^https?://(www\.|console\.)?apify\.com/", "", ref.strip(), flags=re.I)
    key = re.sub(r"^(actors|acts)/", "", key, flags=re.I)
    key = re.sub(r"[?#].*$", "", key).rstrip("/")
    if _ID_RE.match(key):
        return key
    return key.replace("~", "/", 1).lower()


def pair_for(actor_ref):
    """The pair id for the Actor you used before (or a pair id itself). Raises on an unknown Actor."""
    pairs = PAIRS.get("pairs", {})
    if actor_ref in pairs:
        return actor_ref
    key = _actor_key(actor_ref)
    for pid, pair in pairs.items():
        if pair["rival"].lower() == key or pair.get("rivalId") == key:
            return pid
    raise ValueError('No Preternix drop-in is listed for "%s". Known Actors: %s'
                     % (actor_ref, ", ".join(p["rival"] for p in pairs.values())))


TARGETS = {p["rival"]: {"rivalId": p.get("rivalId"), "target": p["ours"], "targetId": p.get("oursId")}
           for p in PAIRS.get("pairs", {}).values()}


def to_preternix_input(actor_ref, rival_input):
    """Your saved input for the old Actor, rewritten for its Preternix drop-in."""
    pid = pair_for(actor_ref)
    pair = PAIRS["pairs"][pid]
    res = to_our_input(pid, rival_input)
    return {"actorId": pair.get("oursId"), "target": pair["ours"], "input": res["input"], "warnings": res["warnings"]}


def normalize_rows(actor_ref, rows, mode="rival"):
    """Preternix rows with the old Actor's column names. mode "rival" (default) or "merge"."""
    return to_rival_rows(pair_for(actor_ref), rows, mode=mode)


def normalize_row(actor_ref, row, mode="rival"):
    return to_rival_row(pair_for(actor_ref), row, mode=mode)

