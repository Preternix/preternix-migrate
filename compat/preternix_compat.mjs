// preternix_compat.mjs: drop-in output-column normalizer for Preternix Actors on Apify.
// Run a Preternix Actor (called by its immutable Actor ID) and get rows back with the column names of the
// Actor you used before, so downstream code, sheets and n8n or Make flows keep working. One file, no
// dependencies, Node.js 18+ or any modern browser.
//
//   import { normalizeRows, toPreternixInput, TARGETS } from './preternix_compat.mjs';
//   const { actorId, input, warnings } = toPreternixInput('clockworks/tiktok-scraper', savedInput);
//   const rows = normalizeRows('clockworks/tiktok-scraper', items);  // the columns your pipeline already reads
//
// Every function takes the old Actor as "owner/name", "owner~name", its Apify Store URL or its Actor ID.
// The mapping tables between BEGIN PAIRS and END PAIRS are generated from pairs.json (tools/embed_pairs.py).
// Based on the Preternix drop-in adapters (11 pairs) and extended to 20 pairs.

// BEGIN PAIRS
export const PAIRS = {"version":"2.0.0","checked":"2026-12-25","pairs":{"compass-crawler-google-places":{"rival":"compass/crawler-google-places","ours":"deepmine/google-maps-scraper","input":{"rules":[{"from":"scrapeSocialMediaProfiles","to":"enrichSocialProfiles","transform":"anyTrue"},{"from":"maximumLeadsEnrichmentRecords","drop":"Employee lead enrichment is not offered. Website emails, phones and social links come with scrapeContacts, which is on by default."},{"from":"leadsEnrichmentDepartments","drop":"Only used by employee lead enrichment, which is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead email verification is not offered. verifyEmails checks the format and mail domain of emails found on each website."},{"from":"scrapeTableReservationProvider","drop":"Table reservation provider data is not offered."},{"from":"scrapeOrderOnline","drop":"Online ordering data is not offered."},{"from":"maxQuestions","drop":"Questions and answers are not offered."},{"from":"includeWebResults","drop":"The web results section is not offered."},{"from":"scrapeDirectories","drop":"This switch is not offered."},{"from":"scrapeImageAuthors","drop":"This switch is not offered."},{"from":"enableCompetitorAnalysis","drop":"AI competitor analysis is not offered."},{"from":"maxCompetitorsToAnalyze","drop":"AI competitor analysis is not offered."},{"from":"allPlacesNoSearchAction","drop":"The Scrape all places mode is not offered. Search with searchStringsArray and an area instead."}],"shared":["searchStringsArray","locationQuery","maxCrawledPlacesPerSearch","language","categoryFilterWords","searchMatching","placeMinimumStars","website","skipClosedPlaces","scrapePlaceDetailPage","scrapeContacts","maxReviews","reviewsStartDate","reviewsSort","reviewsFilterString","reviewsOrigin","scrapeReviewsPersonalData","maxImages","countryCode","city","state","county","postalCode","customGeolocation","startUrls","placeIds"]},"output":{"keep":["tableReservationLinks","tableReservationProviders","bookingLinks","questionsAndAnswers","ownerUpdates","restaurantData","reviewsCount","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchPageUrl","searchString","inputPlaceId","inputStartUrl","language","rank","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state","emails","phones","phonesUncertain","linkedIns","twitters","instagrams","facebooks","youtubes","tiktoks","pinterests","discords","description","phone","phoneUnformatted","imagesCount","openingHours","additionalOpeningHours","claimThisBusiness","peopleAlsoSearch","additionalInfo","reviewsTags","placesTags","imageCategories","gasPrices","reserveTableUrl","googleFoodUrl","website","leadsEnrichment","parentPlaceUrl","hotelDescription","checkInDate","checkOutDate","similarHotelsNearby","hotelReviewSummary","hotelAds","subTitle","ownerDescription","menu","locatedIn","floor","plusCode","reviewsDistribution","wasOpenAtScrapeTime","popularTimesLiveText","popularTimesLivePercent","popularTimesHistogram"],"map":[],"notAvailable":["webResults","userPlaceNote","orderOnline","impressum","facebookProfiles","instagramProfiles","youtubeProfiles","tiktokProfiles","twitterProfiles","servicesLink","reviewsRemovedNotice","updatesFromCustomers","openingHoursBusinessConfirmationText","futureOpeningNote","isExternalServicePlace","externalServiceProvider","externalId"]},"sources":{"rivalColumns":"compass/crawler-google-places publishes no dataset schema; its place columns are read from lukaskrivka/google-maps-with-contact-details, which documents the same place format","ourColumns":"deepmine-mcp-server src/actors.json outputFields (last changed in commit 53743f6)"},"rivalId":"nwua9Gu5YrADL7ZDj","oursId":"tCSAxbHnQ5BBxJOFK"},"lukaskrivka-google-maps-with-contact-details":{"rival":"lukaskrivka/google-maps-with-contact-details","ours":"deepmine/google-maps-scraper","input":{"rules":[{"from":"scrapeSocialMediaProfiles","to":"enrichSocialProfiles","transform":"anyTrue"},{"from":"maximumLeadsEnrichmentRecords","drop":"Employee lead enrichment is not offered. Website emails, phones and social links come with scrapeContacts, which is on by default."},{"from":"leadsEnrichmentDepartments","drop":"Only used by employee lead enrichment, which is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead email verification is not offered. verifyEmails checks the format and mail domain of emails found on each website."},{"from":"scrapeTableReservationProvider","drop":"Table reservation provider data is not offered."},{"from":"scrapeOrderOnline","drop":"Online ordering data is not offered."},{"from":"maxQuestions","drop":"Questions and answers are not offered."},{"from":"includeWebResults","drop":"The web results section is not offered."},{"from":"scrapeDirectories","drop":"This switch is not offered."}],"shared":["searchStringsArray","locationQuery","maxCrawledPlacesPerSearch","language","categoryFilterWords","searchMatching","placeMinimumStars","website","skipClosedPlaces","scrapePlaceDetailPage","countryCode","city","state","county","postalCode","customGeolocation","startUrls"]},"output":{"keep":["tableReservationLinks","tableReservationProviders","bookingLinks","questionsAndAnswers","ownerUpdates","restaurantData","reviewsCount","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchPageUrl","searchString","inputPlaceId","inputStartUrl","language","rank","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state","emails","phones","phonesUncertain","linkedIns","twitters","instagrams","facebooks","youtubes","tiktoks","pinterests","discords","description","phone","phoneUnformatted","imagesCount","openingHours","additionalOpeningHours","claimThisBusiness","peopleAlsoSearch","additionalInfo","reviewsTags","placesTags","imageCategories","gasPrices","reserveTableUrl","googleFoodUrl","website","leadsEnrichment","parentPlaceUrl","hotelDescription","checkInDate","checkOutDate","similarHotelsNearby","hotelReviewSummary","hotelAds","subTitle","ownerDescription","menu","locatedIn","floor","plusCode","reviewsDistribution","wasOpenAtScrapeTime","popularTimesLiveText","popularTimesLivePercent","popularTimesHistogram"],"map":[],"notAvailable":["webResults","userPlaceNote","orderOnline","impressum","facebookProfiles","instagramProfiles","youtubeProfiles","tiktokProfiles","twitterProfiles","servicesLink","reviewsRemovedNotice","updatesFromCustomers","openingHoursBusinessConfirmationText","futureOpeningNote","isExternalServicePlace","externalServiceProvider","externalId"]},"sources":{"rivalColumns":"dataset schema fields of the live lukaskrivka/google-maps-with-contact-details build 0.0.505","ourColumns":"deepmine-mcp-server src/actors.json outputFields (last changed in commit 53743f6)"},"rivalId":"WnMxbsRLNbPeYL6ge","oursId":"tCSAxbHnQ5BBxJOFK"},"compass-google-maps-reviews-scraper":{"rival":"compass/google-maps-reviews-scraper","ours":"deepmine/google-maps-reviews-scraper","input":{"rules":[],"shared":["startUrls","placeIds","maxReviews","reviewsSort","reviewsStartDate","reviewsFilterString","language","reviewsOrigin","personalData"]},"output":{"keep":["text","textTranslated","publishAt","publishedAtDate","likesCount","reviewId","reviewUrl","stars","rating","responseFromOwnerDate","responseFromOwnerText","reviewImageUrls","reviewContext","reviewDetailedRating","reviewOrigin","visitedIn","originalLanguage","translatedLanguage","name","reviewerId","reviewerUrl","reviewerNumberOfReviews","reviewerPhotoUrl","isLocalGuide","title","placeId","address","location","categories","isAdvertisement","categoryName","totalScore","permanentlyClosed","temporarilyClosed","reviewsCount","url","price","cid","fid","imageUrl","hotelStars","scrapedAt","searchString","inputPlaceId","inputStartUrl","language","kgmid","businessProfileId","neighborhood","street","city","countryCode","postalCode","state"],"map":[["rank","placeRank"]],"notAvailable":["searchPageUrl"]},"sources":{"rivalColumns":"dataset schema fields of the live compass/google-maps-reviews-scraper build 0.0.577","ourColumns":"Actor source dataset schema, satellites/google-maps-reviews-scraper (commit 16419f1)"},"rivalId":"Xb8osYTtOjlsgI6k9","oursId":"ncYI1IULrE3QcWDZj"},"apify-instagram-scraper":{"rival":"apify/instagram-scraper","ours":"deepmine/instagram-scraper","input":{"rules":[],"shared":["resultsType","directUrls","resultsLimit","onlyPostsNewerThan","search","searchType","searchLimit","addParentData"]},"output":{"keep":["alt","audioUrl","average","biography","businessAddress","businessCategoryName","caption","carouselImageCount","carouselImages","category","childPosts","coauthorProducers","commentUrl","commentsCount","difficulty","dimensionsHeight","dimensionsWidth","displayUrl","externalUrl","externalUrlShimmed","externalUrls","facebookPage","fbLikeCount","fbid","firstComment","followersCount","followsCount","frequent","fullName","hasChannel","hasPublicStory","hashtags","highlightReelCount","hours","id","ig_business","igtvVideoCount","images","inputUrl","isBusinessAccount","isCommentsDisabled","isPinned","joinedRecently","lat","latestComments","latestIgtvVideos","latestPosts","likesCount","lng","locationId","locationName","location_address","location_city","location_id","location_zip","media","media_count","mentions","music","musicInfo","name","originalHeight","originalWidth","owner","ownerFullName","ownerId","ownerProfilePicUrl","ownerUsername","paidPartnership","phone","postUrl","posts","postsCount","postsPerDay","price_range","private","productType","profilePicUrl","profilePicUrlHD","rare","related","relatedAverage","relatedFrequent","relatedProfiles","relatedRare","replies","repliesCount","searchSource","searchTerm","shortCode","slug","sponsors","taggedUsers","text","threadsNetProfile","timestamp","type","url","username","verified","videoDuration","videoPlayCount","videoUrl"],"map":[["igPlayCount","videoPlayCount"],["sharesCount","shares"],["reshareCount","shares"],["website","externalUrl"]],"notAvailable":["fbPlayCount","isRestrictedProfile","restrictionReason","topPosts","address"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"shu8hvrXbJbY3Eb9W","oursId":"wUmOKV5HV0IaQ4r4d"},"apify-instagram-reel-scraper":{"rival":"apify/instagram-reel-scraper","ours":"deepmine/instagram-reels-search","input":{"rules":[{"special":"igReelUsernames"},{"from":"resultsLimit","to":"maxReelsPerProfile"},{"from":"skipTrialReels","pass":"Trial reels are not separated on this Actor yet, so this switch has no effect."},{"from":"includeSharesCount","drop":"Share counts are already in every row as shareCount, at no extra charge."},{"from":"includeDownloadedVideo","drop":"Video files are not stored. Every row has a videoUrl link instead."}],"shared":["onlyPostsNewerThan","skipPinnedPosts","includeTranscript","proxyConfiguration"]},"output":{"keep":["caption","shortCode","fbLikeCount","sponsors","locationName","locationId","isCommentsDisabled","videoUrl","audioUrl","images","firstComment","latestComments","transcript","inputUrl","productType","isPinned","alt"],"map":[["id","reelId"],["type","mediaType","igType"],["url","reelUrl"],["hashtags","hashtags","nullToList"],["mentions","mentions","nullToList"],["commentsCount","comments"],["likesCount","likes"],["videoPlayCount","plays"],["igPlayCount","plays"],["reshareCount","shareCount"],["sharesCount","shareCount"],["timestamp","postedAt","isoMillis"],["displayUrl","cover"],["dimensionsHeight","videoHeight"],["dimensionsWidth","videoWidth"],["videoDuration","durationSeconds"],["ownerUsername","authorUsername"],["ownerFullName","authorFullName"],["ownerId","authorId"],["ownerProfilePicUrl","authorAvatar"],["paidPartnership","isPaidPartnership"],["coauthorProducers","collaborators"],["taggedUsers","taggedUsers",{"fn":"itemsMap","map":{"username":"username","id":"id","full_name":"fullName","is_verified":"isVerified","profile_pic_url":"profilePicUrl"}}],["musicInfo.artist_name","audioArtist"],["musicInfo.song_name","audioTitle"],["musicInfo.uses_original_audio","isOriginalAudio"],["musicInfo.audio_id","audioId"],["searchTerm","keyword"]],"notAvailable":["originalHeight","originalWidth","fbPlayCount","childPosts","affiliate","downloadedVideo","facebookPage","threadsNetProfile"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"xMc5Ga1oCONPmWJIa","oursId":"snzcjRT2aFXVctn7N"},"apify-instagram-profile-scraper":{"rival":"apify/instagram-profile-scraper","ours":"deepmine/instagram-profile-scraper","input":{"rules":[{"from":"includeAboutSection","drop":"About-account data (date joined, country of origin) is not offered. Bio, links, category and public contact fields come with includeDetails, which is on by default."}],"shared":["usernames"]},"output":{"keep":["id","username","url","fullName","biography","externalUrl","externalUrlShimmed","externalUrls","followersCount","followsCount","hasChannel","highlightReelCount","isBusinessAccount","joinedRecently","businessCategoryName","private","verified","profilePicUrl","profilePicUrlHD","facebookPage","igtvVideoCount","relatedProfiles","latestIgtvVideos","postsCount","latestPosts","hasPublicStory","businessAddress","fbid","threadsNetProfile","inputUrl"],"map":[],"notAvailable":["isRestrictedProfile","restrictionReason","searchTerm","searchSource","error","errorDescription","requestErrorMessages"]},"sources":{"rivalColumns":"dataset schema fields of the live apify/instagram-profile-scraper build 0.0.739","ourColumns":"dataset schema fields of the live deepmine/instagram-profile-scraper build 0.29.1"},"rivalId":"dSCLg0C3YEZ83HzYX","oursId":"1KZWzXLQKCUEM7zyC"},"clockworks-tiktok-scraper":{"rival":"clockworks/tiktok-scraper","ours":"deepmine/tiktok-scraper","input":{"rules":[{"from":"postURLs","to":"startUrls","append":true},{"from":"resultsPerPage","to":"resultsPerInput"},{"from":"profileScrapeSections","to":"profileSections"},{"from":"oldestPostDateUnified","to":"postedAfter"},{"from":"newestPostDate","to":"postedBefore"},{"from":"leastDiggs","to":"minLikes"},{"from":"mostDiggs","to":"maxLikes"},{"from":"searchSection","to":"searchType","map":{"/video":"videos","/user":"creators"},"dropValues":[""]},{"from":"videoSearchSorting","to":"sortOrder","map":{"MOST_RELEVANT":"relevance","MOST_LIKED":"mostLikes","LATEST":"mostRecent"}},{"from":"videoSearchDateFilter","to":"datePosted","map":{"ALL_TIME":"allTime","PAST_24_HOURS":"today","PAST_WEEK":"thisWeek","PAST_MONTH":"thisMonth","LAST_3_MONTHS":"3months","LAST_6_MONTHS":"6months"}},{"from":"topLevelCommentsPerPost","to":"maxCommentsPerVideo"},{"from":"commentsPerPost","to":"maxCommentsPerVideo"},{"from":"downloadSubtitlesOptions","to":"includeSubtitles","map":{"NEVER_DOWNLOAD_SUBTITLES":false,"DOWNLOAD_SUBTITLES":true,"DOWNLOAD_AND_TRANSCRIBE_VIDEOS_WITHOUT_SUBTITLES":true,"TRANSCRIBE_ALL_VIDEOS":true}},{"from":"proxyCountryCode","to":"proxyCountryCode","dropValues":["None",""]},{"from":"maxFollowersPerProfile","drop":"Follower lists are not collected."},{"from":"maxFollowingPerProfile","drop":"Following lists are not collected."},{"from":"scrapeRelatedVideos","drop":"Related videos are not collected."},{"from":"scrapeRelatedSearchWords","drop":"Rows already carry relatedSearches when TikTok shows them."},{"from":"aiVideoDescription","drop":"AI video descriptions are not generated."},{"from":"aiVideoSummary","drop":"AI video summaries are not generated."},{"from":"shouldDownloadAvatars","drop":"Avatar files are not stored. authorMeta.avatar holds the link."},{"from":"shouldDownloadMusicCovers","drop":"Sound cover files are not stored. musicMeta.coverMediumUrl holds the link."},{"from":"shouldDownloadVideos","pass":"Video file storage depends on the Actor version you run. Every row has a videoUrl link."},{"from":"shouldDownloadCovers","pass":"Cover file storage depends on the Actor version you run. Every row has a cover link."},{"from":"shouldDownloadSlideshowImages","pass":"Slideshow file storage depends on the Actor version you run. Rows carry the image links."},{"from":"videoKvStoreIdOrName","pass":"Only used when file storage is on."}],"shared":["hashtags","profiles","searchQueries","profileSorting","excludePinnedPosts","maxProfilesPerQuery","maxRepliesPerComment","scrapeAdditionalAuthorMeta","proxyConfiguration"]},"output":{"keep":["isAd","isPinned","isSponsored","hasTikTokShopProduct","isAiGenerated"],"map":[["id","videoId"],["text","caption","nullToEmpty"],["textLanguage","captionLanguage"],["createTime","postedAt","isoToEpoch"],["createTimeISO","postedAt","isoMillis"],["webVideoUrl","url"],["locationCreated","country"],["authorMeta.id","creatorId"],["authorMeta.name","creator"],["authorMeta.profileUrl","creator","tiktokProfileUrl"],["authorMeta.nickName","creatorName"],["authorMeta.verified","creatorVerified"],["authorMeta.signature","creatorBio","nullToEmpty"],["authorMeta.bioLink","creatorBioLink"],["authorMeta.originalAvatarUrl","creatorAvatar"],["authorMeta.avatar","creatorAvatar"],["authorMeta.privateAccount","creatorPrivate"],["authorMeta.ttSeller","ttSeller"],["authorMeta.following","creatorFollowing"],["authorMeta.friends","creatorFriends"],["authorMeta.fans","followers"],["authorMeta.heart","creatorLikes"],["authorMeta.video","creatorVideos"],["authorMeta.digg","creatorLikedVideos"],["musicMeta.musicName","music"],["musicMeta.musicAuthor","soundAuthor"],["musicMeta.musicOriginal","soundIsOriginal"],["musicMeta.playUrl","soundAudioUrl"],["musicMeta.coverMediumUrl","soundCover"],["musicMeta.originalCoverMediumUrl","soundCover"],["musicMeta.musicId","soundId"],["musicMeta.musicAlbum","soundAlbum"],["mediaUrls","*","emptyList"],["videoMeta.height","height"],["videoMeta.width","width"],["videoMeta.duration","durationSeconds"],["videoMeta.coverUrl","cover"],["videoMeta.originalCoverUrl","cover"],["videoMeta.definition","definition"],["videoMeta.format","format"],["videoMeta.subtitleLinks","subtitleLinks","clockworksSubtitles"],["videoMeta.downloadAddr","videoUrl"],["diggCount","likes"],["shareCount","shares"],["playCount","plays"],["collectCount","saves"],["commentCount","comments"],["repostCount","reposts"],["detailedMentions","mentionedUsers","clockworksMentions"],["isSlideshow","isPhotoPost","isTrue"],["hashtags","hashtags",{"fn":"itemsWrap","key":"name"}],["mentions","mentions","prefixAt"]],"special":["clockworksSource","clockworksSlideshow","clockworksLocation"],"notAvailable":["commentsDatasetUrl","effectStickers","isStory","isMuted","authorMeta.roomId","videoMeta.originalDownloadAddr"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"GdWCkxBtKWOsKjdch","oursId":"vWLDh80tLmggRWba3"},"xmolodtsov-tiktok-search-scraper":{"rival":"xmolodtsov/tiktok-search-scraper","ours":"deepmine/tiktok-search-api","input":{"rules":[{"from":"searchMode","to":"searchMode","map":{"VIDEOS":"videos","CREATORS":"creators"}},{"from":"maxItems","to":"maxVideosTotal"},{"from":"maxItemsPerKeyword","to":"maxVideosPerKeyword"},{"from":"dateRange","to":"datePosted","dropValues":["ALL"],"map":{"THIS_WEEK":"thisWeek","THIS_MONTH":"thisMonth","LAST_3_MONTHS":"3months","LAST_6_MONTHS":"6months"}},{"from":"serverSideSorting","to":"sortOrder","dropValues":["OFF"],"map":{"MOST_LIKED":"mostLikes"}},{"from":"sortType","to":"sortOrder","map":{"RELEVANCE":"relevance","MOST_LIKED":"mostLikes","DATE_POSTED":"mostRecent"}},{"from":"maxPostsPerAuthor","to":"maxVideosPerAuthor"},{"from":"includeTranscript","to":"includeTranscripts"},{"from":"searchCountry","drop":"Searching from another country is not offered."},{"from":"downloadVideos","drop":"Video files are not stored. Every row has a videoUrl link."},{"from":"videoQuality","drop":"Only used with downloadVideos, which is not offered."},{"from":"includeSlideshowImages","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"expansion","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"relevanceThreshold","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"maxRepliesPerComment","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"includeSearchKeywords","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"location","drop":"No matching option on deepmine/tiktok-search-api; it is left out."},{"from":"proxyConfiguration","drop":"No matching option on deepmine/tiktok-search-api; it is left out."}],"shared":["keywords","videoUrls","uniqueAuthors","commentsPerPost","includeAuthorProfile","transcriptLanguage","minLikes","maxLikes","minPlays","maxPlays"]},"output":{"keep":["keyword","id","likes","comments","shares","nickname","verified","videoCount"],"map":[["title","desc"],["views","plays"],["postPage","url"],["searchKeyword","keyword"],["uniqueId",["handle","author"]],["followerCount","followers"],["followingCount","following"],["heartCount","authorLikes"],["signature",["bio","authorBio"]],["avatarLarger","authorAvatarLarge"],["profileUrl",[["handle","tiktokProfileUrl"],["author","tiktokProfileUrl"]]]],"notAvailable":["uploadedAtFormatted","rank","type","avatarThumb","avatarMedium"]},"sources":{"rivalColumns":"dataset view columns of the live xmolodtsov/tiktok-search-scraper build 0.1.61","ourColumns":"dataset schema fields of the live deepmine/tiktok-search-api build 1.35.2"},"rivalId":"9ClZjZnyfJM6H05Uf","oursId":"1SpIR6vF0cL8oUfaU"},"clockworks-tiktok-comments-scraper":{"rival":"clockworks/tiktok-comments-scraper","ours":"deepmine/tiktok-comments-scraper","input":{"rules":[{"from":"postURLs","to":"videos","append":true},{"from":"topLevelCommentsPerPost","to":"maxCommentsPerVideo"},{"from":"commentsPerPost","to":"maxCommentsPerVideo"},{"special":"repliesSwitch"},{"from":"resultsPerPage","to":"videosPerProfile"},{"from":"profileScrapeSections","to":"profileSections"},{"from":"oldestPostDateUnified","to":"postedAfter"},{"from":"newestPostDate","to":"postedBefore"}],"shared":["profiles","profileSorting","excludePinnedPosts","maxRepliesPerComment","proxyConfiguration"]},"output":{"keep":["text","mentions","input"],"map":[["cid","commentId"],["createTime","postedAtTimestamp"],["createTimeISO","postedAt","isoMillis"],["diggCount","likes"],["replyCommentTotal","replies"],["uniqueId","commenterUsername"],["uid","commenterId"],["avatarThumbnail","commenterAvatar"],["repliesToId",["replyToCommentId","parentCommentId"]],["likedByAuthor","isLikedByCreator"],["pinnedByAuthor","isPinned"],["videoWebUrl","videoUrl"],["submittedVideoUrl","input"],["images","imageUrls","nullToList"],["sticker","stickerUrl"],["detailedMentions","mentionedUsers","clockworksMentions"]],"notAvailable":[]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"BDec00yAmCm1QbMEI","oursId":"ta2wlC3ylMM9Gio8v"},"streamers-youtube-scraper":{"rival":"streamers/youtube-scraper","ours":"deepmine/youtube-scraper","input":{"rules":[{"special":"youtubeTranscription"},{"from":"aiVideoDescription","pass":"AI video descriptions are not generated; the column stays empty."},{"from":"aiVideoSummary","pass":"AI video summaries are not generated; the column stays empty."}],"shared":["searchQueries","maxResults","maxResultsShorts","maxResultStreams","startUrls","transcriptionAndSubtitle","subtitlesLanguage","subtitlesFormat","sortingOrder","dateFilter","videoType","lengthFilter","isHD","hasSubtitles","hasCC","is3D","isLive","isBought","is4K","is360","hasLocation","isHDR","isVR180","oldestPostDate","sortVideosBy","aiVideoDescription","aiVideoSummary","saveSubsToKVS","preferAutoGeneratedSubtitles"]},"output":{"keep":["channelAvatarUrl","channelBannerUrl","channelDescription","channelId","channelJoinedDate","channelLocation","channelName","channelTotalVideos","channelTotalViews","channelUrl","channelUsername","collaborators","commentsCount","commentsTurnedOff","date","descriptionLinks","duration","fromYTUrl","hashtags","id","input","isAgeRestricted","isChannelVerified","isMembersOnly","isMonetized","isPaidContent","likes","location","numberOfSubscribers","order","subtitles","text","thumbnailUrl","title","transcriptionUrl","translatedText","translatedTitle","type","url","viewCount"],"map":[],"notAvailable":["aiVideoDescription","aiVideoSummary"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"h7sDV53CddomktSi5","oursId":"5VwXmeTWZgeo0fxXf"},"pintostudio-youtube-transcript-scraper":{"rival":"pintostudio/youtube-transcript-scraper","ours":"deepmine/youtube-transcript-scraper","input":{"rules":[{"from":"videoUrl","to":"urls","transform":"toList"},{"from":"targetLanguage","to":"languages","transform":"toList"}],"shared":[]},"output":{"keep":[],"map":[["data","transcript","pintoSegments"]],"notAvailable":[]},"sources":{"rivalColumns":"dataset schema fields of the live pintostudio/youtube-transcript-scraper build 1.0.63","ourColumns":"dataset schema fields of the live deepmine/youtube-transcript-scraper build 0.19.1"},"rivalId":"faVsWy9VTSNVIhWpR","oursId":"OWaOXhgz5ctv4lyHA"},"curious-coder-linkedin-jobs-scraper":{"rival":"curious_coder/linkedin-jobs-scraper","ours":"deepmine/linkedin-jobs-search","input":{"rules":[{"special":"linkedinUrls"},{"from":"datePosted","to":"postedWithin","map":{"anyTime":"anyTime","past24Hours":"past24Hours","pastWeek":"pastWeek","pastMonth":"pastMonth"}},{"from":"companyIds","to":"companies","append":true},{"from":"scrapeCompany","to":"includeCompanyDetails"},{"from":"limitPerSource","to":"maxResults","bounds":[1,null]},{"from":"count","to":"maxResults","bounds":[1,null]},{"from":"splitByLocation","drop":"Large searches are split by region and time window automatically."},{"from":"splitCountry","drop":"Large searches are split by region and time window automatically."},{"from":"autoConvertToAiSearch","drop":"Not needed: the classic job search filters are used directly."},{"special":"rivalHtmlOn"}],"shared":["keywords","location","geoId","distance","under10Applicants","proxyConfiguration"]},"output":{"keep":["title","companyLogo","location","benefits","applyUrl","jobPosterName","jobPosterTitle","jobPosterPhoto","employmentType","industries","descriptionHtml"],"map":[["id","jobId"],["link","jobUrl"],["companyName","company"],["companyLinkedinUrl","companyUrl"],["salaryInfo","salary","salaryInfo"],["postedAt","postedAt","dateOnly"],["applicantsCount","applicants","toText"],["descriptionText","description"],["jobPosterProfileUrl","jobPosterUrl"],["seniorityLevel","seniority"],["companyDescription","companyDescription"],["companyWebsite","companyWebsite"],["companySlogan","companySlogan"],["companyEmployeesCount","companyEmployeesOnLinkedIn"],["companyAddress.streetAddress","companyStreetAddress"],["companyAddress.addressLocality","companyCity"],["companyAddress.addressRegion","companyRegion"],["companyAddress.postalCode","companyPostalCode"],["companyAddress.addressCountry","companyCountry"],["postedAtRelative","postedTimeAgo"],["inputUrl","searchUrl"]],"notAvailable":["jobFunction","trackingId","refId"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"hKByXkMQaC5Qt9UMN","oursId":"0IXbIKrdAJaQ1rQVM"},"valig-linkedin-jobs-scraper":{"rival":"valig/linkedin-jobs-scraper","ours":"deepmine/linkedin-jobs-search","input":{"rules":[{"from":"datePosted","to":"postedWithin","map":{"":"anyTime","r86400":"past24Hours","r604800":"pastWeek","r2592000":"pastMonth"}},{"from":"companyName","to":"companies","append":true,"transform":"toList"},{"from":"companyId","to":"companies","append":true,"transform":"toList"},{"from":"limit","to":"maxResults","bounds":[1,null]},{"from":"skipJobId","to":"skipJobIds"},{"from":"titleInclude","to":"titleIncludes"},{"from":"titleExclude","to":"titleExcludes"},{"special":"linkedinUrlParams"}],"shared":["keywords","location","easyApply","under10Applicants","proxyConfiguration"]},"output":{"keep":["title","location","companyUrl","salary","postedTimeAgo","description","descriptionHtml"],"map":[["id","jobId"],["url","jobUrl"],["companyName","company"],["recruiterName","jobPosterName"],["recruiterUrl","jobPosterUrl"],["experienceLevel","seniority"],["contractType","employmentType"],["sector","industries"],["applyType","isEasyApply","applyType"],["postedDate","postedAt","dateOnly"],["applicationsCount","applicantsText"]],"notAvailable":["workType"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"RIGGeqD6RqKmlVoQU","oursId":"0IXbIKrdAJaQ1rQVM"},"trudax-reddit-scraper-lite":{"rival":"trudax/reddit-scraper-lite","ours":"deepmine/reddit-scraper","targets":["deepmine/reddit-scraper","deepmine/reddit-api"],"input":{"rules":[{"special":"trudaxSearchType"},{"special":"trudaxComments"},{"from":"searchCommunityName","to":"withinSubreddit","dropValues":[""]},{"from":"startUrls","to":"startUrls","transform":"urlObjects"},{"special":"trudaxSort"},{"special":"searchTimeFromTime"},{"from":"maxItems","to":"maxResults","bounds":[1,null]},{"from":"maxPostCount","to":"maxItemsPerSource","bounds":[1,100000]},{"from":"postDateLimit","to":"postedAfter"},{"from":"commentDateLimit","to":"onlyCommentsNewerThan"},{"from":"proxy","drop":"Proxies are picked automatically: datacenter first, residential only when Reddit refuses a request."},{"from":"includeMediaLinks","drop":"Media links, votes and comment counts are in every row already."},{"from":"skipUserPosts","drop":"User pages return posts and comments; filter by dataType if you only want one."},{"from":"skipCommunity","drop":"Community info rows are only added when you ask for them."},{"from":"maxCommunitiesCount","drop":"Use maxItemsPerSource to cap each source."},{"from":"maxUserCount","drop":"Use maxItemsPerSource to cap each source."},{"from":"scrollTimeout","drop":"No browser is used, so there is nothing to scroll."},{"from":"navigationTimeout","drop":"No browser is used, so there is no page navigation timeout."},{"from":"maxRequestRetries","drop":"Retries are automatic."},{"from":"debugMode","drop":"The run log already explains what each source returned."},{"from":"sessionToken","drop":"No Reddit login is needed or used."}],"targetRules":{"deepmine/reddit-api":[{"from":"searchType","to":"searchType","map":{"posts":"posts","comments":"comments","communities":"communities","users":"users"}},{"from":"onlyCommentsNewerThan","drop":"Use postedAfter on this Actor."}]},"shared":["searches","time","includeNSFW"]},"output":{"keep":["body","category","commentKarma","communityName","createdAt","dataType","description","flair","headerImage","id","imageUrls","isAd","isVideo","name","numberOfMembers","numberOfReplies","over18","parentId","parsedCommunityName","parsedId","postId","postKarma","scrapedAt","title","upVotes","url","userIcon","username"],"map":[["authorFlair",["authorFlair","authorFlairText"]],["numberOfComments",["numberOfComments","commentsCount"]],["upVoteRatio",["upVoteRatio","upvoteRatio"]],["userId",["userId","authorId"]],["thumbnailUrl",["thumbnailUrl","thumbnail"]],["html",["html","bodyHtml"]],["link",["link","contentUrl"]],["videoUrls",["videoUrls",["videoUrl","toList"]]]],"notAvailable":[]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"oAuCIx3ItNrs2okjQ","oursId":"avf0RUdxmNzcfNrQL"},"automation-lab-reddit-scraper":{"rival":"automation-lab/reddit-scraper","ours":"deepmine/reddit-scraper","targets":["deepmine/reddit-scraper","deepmine/reddit-api"],"input":{"rules":[{"from":"urls","to":"startUrls","append":true,"transform":"urlObjects"},{"from":"url","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"commentUrl","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"comment_url","to":"startUrls","append":true,"transform":"urlObjects","reverse":false},{"from":"searchQueries","to":"searches","append":true},{"from":"searchQuery","to":"searches","append":true,"transform":"toList","reverse":false},{"from":"searchSubreddit","to":"withinSubreddit"},{"from":"timeFilter","to":"time"},{"special":"searchTimeFromTime","timeKey":"timeFilter"},{"from":"maxPostsPerSource","to":"maxItemsPerSource","bounds":[1,100000]},{"from":"includeNsfw","to":"includeNSFW"},{"from":"commentSort","to":"commentSort","map":{"best":"confidence","confidence":"confidence","top":"top","new":"new","controversial":"controversial","old":"old","qa":"qa"},"dropValues":[""]},{"from":"outputFormat","to":"outputFormat","map":{"default":"standard","rag-markdown":"rag_markdown","jsonl-finetune":"jsonl-finetune"}},{"from":"deduplicatePosts","drop":"Duplicate posts are always removed."},{"from":"commentContextDepth","drop":"The available comment tree is returned and the target comment is flagged."},{"from":"mcpDestinationConnector","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpDestinationToolName","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpDestinationTarget","drop":"Use an Apify integration or webhook to send results elsewhere."},{"from":"mcpExportMaxItems","drop":"Use an Apify integration or webhook to send results elsewhere."}],"targetRules":{"deepmine/reddit-api":[{"from":"outputFormat","to":"outputFormat","map":{"standard":"json","rag_markdown":"rag_markdown"}},{"from":"commentContextMode","drop":"Comment context mode is offered on deepmine/reddit-scraper."},{"from":"filterKeywords","drop":"Keyword filters are offered on deepmine/reddit-scraper."},{"from":"filterKeywordMode","drop":"Keyword filters are offered on deepmine/reddit-scraper."}]},"shared":["sort","includeComments","maxCommentsPerPost","commentDepth","commentContextMode","filterKeywords","filterKeywordMode","postedAfter","postedBefore","proxyConfiguration"]},"output":{"keep":["title","body","url","createdAt","parentId","postId","postTitle","depth","isTargetComment","permalink","upvoteRatio"],"map":[["author",["author","username"]],["subreddit",["subreddit","parsedCommunityName"]],["score",["score","upVotes"]],["numComments",["numComments","commentsCount","numberOfComments"]],["type",["type","dataType"]],["isNSFW",["isNSFW","over18"]]],"notAvailable":["sourceCommentCount","extractedCommentCount","commentCoverage","targetCommentId","targetType","commentContextClassification"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"aYMxR9AqRjxmgzcwB","oursId":"avf0RUdxmNzcfNrQL"},"junglee-amazon-crawler":{"rival":"junglee/amazon-crawler","ours":"deepmine/amazon-scraper","input":{"rules":[],"shared":["categoryOrProductUrls","maxItemsPerStartUrl","language","proxyCountry","maxSearchPagesPerStartUrl","maxProductVariantsAsSeparateResults","maxOffers","scrapeSellers","useCaptchaSolver","scrapeProductVariantPrices","scrapeProductDetails","countryCode","zipCode","locationDeliverableRoutes"]},"output":{"keep":["title","url","asin","inStock","inStockText","brand","author","stars","reviewsCount","answeredQuestions","breadCrumbs","thumbnailImage","galleryThumbnails","highResolutionImages","description","features","attributes","variantAsins","variantAttributes","variantDetails","delivery","fastestDelivery","returnPolicy","support","bestsellerRanks","locationText","loadedCountryCode","monthlyPurchaseVolume","isAmazonChoice","amazonChoiceText","priceRange","productOverview","importantInformation","aPlusContent","brandStory","bookDescription","manufacturerAttributes","aiReviewsSummary","hasReviews","videosCount","condition","originalAsin","input","unNormalizedProductUrl","sustainabilityFeatures"],"map":[["price","*",{"fn":"money","value":"priceValue","currency":"currency"}],["listPrice","*",{"fn":"money","value":"listPriceValue","currency":"currency"}],["shippingPrice","*",{"fn":"money","value":"shippingPriceValue","currency":"currency"}],["starsBreakdown.5star","fiveStarPercent","pctToFraction"],["starsBreakdown.4star","fourStarPercent","pctToFraction"],["starsBreakdown.3star","threeStarPercent","pctToFraction"],["starsBreakdown.2star","twoStarPercent","pctToFraction"],["starsBreakdown.1star","oneStarPercent","pctToFraction"],["seller.name",["sellerName","soldBy"]],["seller.id","sellerId"],["seller.url","sellerUrl"],["seller.reviewsCount","sellerRatingsCount"],["seller.averageRating","sellerStars"],["reviewsLink","reviewsUrl"],["visitStoreLink","storeUrl"],["priceVariants","variantPrices"],["offers","offersJson","parseJson"],["productComparison","productComparisonAsins","asinObjects"]],"reverse":[["priceValue","price.value"],["currency","price.currency","currencyCode"],["price","price","moneyText"],["listPriceValue","listPrice.value"],["listPrice","listPrice","moneyText"],["shippingPriceValue","shippingPrice.value"],["shippingPrice","shippingPrice","moneyText"]],"notAvailable":["attributesMapped","bestsellerPageData","categoryPageData"]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"BG3WDrGdteHgZgbPK","oursId":"GsN8igy4o34xIpKM8"},"apify-facebook-posts-scraper":{"rival":"apify/facebook-posts-scraper","ours":"deepmine/facebook-posts-scraper","input":{"rules":[{"special":"apifyCompatibleOn"}],"shared":["startUrls","resultsLimit","captionText","onlyPostsNewerThan","onlyPostsOlderThan"]},"output":{"keep":["facebookUrl","postId","url","time","timestamp","timeCreated","timestampCreated","text","textReferences","user","pageName","collaborators","likes","comments","shares","topReactionsCount","reactionLikeCount","reactionLoveCount","reactionHahaCount","reactionWowCount","reactionSadCount","reactionAngryCount","reactionCareCount","media","link","actionLink","previewTitle","previewDescription","previewSource","previewTarget","isVideo","viewsCount","videoPostViewCount","liveViewerCount","feedbackId","sharedPost","paidPartnership","topComments"],"map":[],"notAvailable":[]},"sources":{"rivalColumns":"dataset schema fields of the live apify/facebook-posts-scraper build 0.0.442","ourColumns":"dataset schema fields of the live deepmine/facebook-posts-scraper build 1.32.1"},"rivalId":"KoJrdxJCTtpon81KY","oursId":"XGivOUAkUfVQgA5h9"},"apify-facebook-comments-scraper":{"rival":"apify/facebook-comments-scraper","ours":"deepmine/facebook-comments-scraper","input":{"rules":[],"shared":["startUrls","resultsLimit","includeNestedComments","viewOption","onlyCommentsNewerThan"]},"output":{"keep":["facebookUrl","postTitle","postDescription","commentUrl","commentId","id","feedbackId","date","text","attachments","author","profileUrl","profileId","profileName","profilePicture","likesCount","commentsCount","threadingDepth","replyToCommentId","parentComment","parentReply"],"map":[["name","profileName"]],"notAvailable":["comments"]},"sources":{"rivalColumns":"dataset schema fields of the live apify/facebook-comments-scraper build 0.0.412","ourColumns":"dataset schema fields of the live deepmine/facebook-comments-scraper build 0.16.2"},"rivalId":"us5srxAYnsrkgUv2v","oursId":"zr30S8WDFvgRPbIBF"},"curious-coder-facebook-ads-library-scraper":{"rival":"curious_coder/facebook-ads-library-scraper","ours":"deepmine/meta-ad-library","input":{"rules":[{"from":"urls","to":"startUrls","transform":"urlObjects"},{"from":"limitPerSource","to":"maxAdsPerQuery"},{"from":"count","to":"maxAdsPerQuery"},{"from":"scrapeAdDetails","to":"includeAdDetails"},{"from":"scrapePageAds.activeStatus","to":"activeStatus"},{"from":"scrapePageAds.sortBy","to":"sortBy","map":{"impressions_desc":"impressions","most_recent":"recent"}},{"from":"scrapePageAds.countryCode","to":"country"},{"from":"proxy","to":"proxyConfiguration"},{"from":"scrapePageAds.period","drop":"Relative periods are not offered. Set dateFrom to a YYYY-MM-DD date instead."},{"from":"runTag","drop":"Run tags are not read by deepmine/meta-ad-library."}],"shared":[]},"output":{"keep":["spend","currency"],"map":[["page_name","pageName"],["ad_library_url","adLibraryUrl"],["is_active","isActive"],["ad_archive_id","adArchiveId"],["page_id","pageId"],["collation_count","collationCount"],["ads_count","adsCount"]],"notAvailable":["start_date_formatted","end_date_formatted","publisher_platform","reach_estimate","impressions_with_index","snapshot","categories","position","total","url","advertiser","aaa_info","targeted_or_reached_countries","transparency_by_location","is_transparency_by_location_eligible","verified_voice_context","regional_regulation_data","fev_info","violation_types","is_violating_eu_siep","pageInfo","page_is_deleted","ad_id","collation_id","start_date","end_date","total_active_time","is_aaa_eligible","gated_type","hide_data_status","contains_digital_created_media","contains_sensitive_content","has_user_reported","report_count","menu_items","state_media_run_label","runTag","error","errorCode","body"]},"sources":{"rivalColumns":"dataset view columns of the live curious_coder/facebook-ads-library-scraper build 2.7.30","ourColumns":"dataset schema fields of the live deepmine/meta-ad-library build 0.16.5"},"rivalId":"XtaWFhbtfxyzqrFmd","oursId":"wzZZyjZ3cBiGxpCix"},"apify-google-search-scraper":{"rival":"apify/google-search-scraper","ours":"deepmine/google-search-scraper","input":{"rules":[{"special":"googleQueries"},{"from":"searchLanguage","to":"languageCode","dropValues":[""]},{"from":"languageCode","to":"languageCode","dropValues":[""]},{"from":"countryCode","to":"countryCode","dropValues":[""]},{"from":"locationUule","to":"uule"},{"from":"quickDateRange","to":"tbs","transform":"qdr"},{"from":"fileTypes","to":"fileType","transform":"firstOfList"},{"from":"aiOverview","to":"includeAiOverview","transform":"alwaysTrue","reverse":false},{"from":"relatedToSite","drop":"Google no longer supports related: searches."},{"from":"focusOnPaidAds","pass":"Ads are returned when Google shows them; rows carry isPaid."},{"from":"saveHtml","drop":"Raw page HTML is not stored."},{"from":"saveHtmlToKeyValueStore","drop":"Raw page HTML is not stored."},{"from":"includeIcons","drop":"Result icons are not included."},{"from":"aiModeSearch","drop":"AI Mode answers are not collected yet."},{"from":"geminiSearch","drop":"Gemini answers are not collected."},{"from":"perplexitySearch","drop":"Perplexity answers are not collected."},{"from":"chatGptSearch","drop":"ChatGPT answers are not collected."},{"from":"copilotSearch","drop":"Copilot answers are not collected."},{"from":"websiteContentScraper","drop":"Result page contents are not collected."},{"from":"maximumLeadsEnrichmentRecords","drop":"Lead enrichment is not offered."},{"from":"leadsEnrichmentDepartments","drop":"Lead enrichment is not offered."},{"from":"verifyLeadsEnrichmentEmails","drop":"Lead enrichment is not offered."},{"from":"linkProspecting","drop":"Link prospecting is not offered."}],"shared":["maxPagesPerQuery","site","mobileResults","includeUnfilteredResults","resultsPerPage","maxConcurrency","proxyConfiguration"]},"output":{"keep":["type","position","title","url","displayedUrl","description","emphasizedKeywords"],"map":[["searchQuery","*","serpQuery"],["siteLinks","sitelinks","nullToList"],["date","date"]],"notAvailable":["productInfo"],"reverse":[["searchQuery","searchQuery.term"],["page","searchQuery.page"],["countryCode","searchQuery.countryCode","lower"],["languageCode","searchQuery.languageCode"],["searchUrl","searchQuery.url"]]},"sources":{"tables":"Preternix drop-in adapter tables, checked against live builds on 2026-12-15"},"rivalId":"nFJndFXA5zjCTuudP","oursId":"uc5ZtP1Rj3ehlCb5K"}},"schemas":{"deepmine/amazon-scraper":{"categoryOrProductUrls":{"type":"array"},"keywords":{"type":"array"},"maxItemsPerStartUrl":{"type":"integer","min":1},"scrapeProductDetails":{"type":"boolean"},"maxOffers":{"type":"integer","min":0},"scrapeSellers":{"type":"boolean"},"asins":{"type":"array"},"domain":{"type":"string"},"sort":{"type":"string","enum":["featured","price-asc","price-desc","avg-review","newest","best-sellers","relevance","price-low-to-high","price-high-to-low","avg-customer-review","newest-arrivals"]},"includeSponsored":{"type":"boolean"},"minRating":{"type":"string","enum":["4.5","4","3.5","3","2","1"]},"minPrice":{"type":"integer","min":0},"maxPrice":{"type":"integer","min":0},"primeOnly":{"type":"boolean"},"zipCode":{"type":"string"},"countryCode":{"type":"string"},"maxProductVariantsAsSeparateResults":{"type":"integer","min":0},"outputFormat":{"type":"string"},"proxyConfiguration":{"type":"object"},"maxSearchPagesPerStartUrl":{"type":"integer","min":1},"maxConcurrency":{"type":"integer","min":1,"max":32},"language":{"type":"string"},"scrapeProductVariantPrices":{"type":"boolean"},"useCaptchaSolver":{"type":"boolean"},"proxyCountry":{"type":"string"},"locationDeliverableRoutes":{"type":"array"}},"deepmine/facebook-comments-scraper":{"startUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"includeNestedComments":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"viewOption":{"type":"string"},"onlyCommentsNewerThan":{"type":"string"},"onlyCommentsOlderThan":{"type":"string"},"proxyConfiguration":{"type":"object"},"residentialFallback":{"type":"boolean"},"postUrls":{"type":"array"},"targetComments":{"type":"integer","min":-1},"orderingMode":{"type":"string"},"includeReplies":{"type":"boolean"},"proxyUrls":{"type":"array"}},"deepmine/facebook-posts-scraper":{"startUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"captionText":{"type":"boolean"},"onlyPostsNewerThan":{"type":"string"},"onlyPostsOlderThan":{"type":"string"},"searchQueries":{"type":"array"},"searchSortBy":{"type":"string","enum":["top","recent"]},"searchLocation":{"type":"string"},"includeComments":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1},"viewOption":{"type":"string","enum":["RANKED_UNFILTERED","RANKED_THREADED","RECENT_ACTIVITY"]},"includeNestedComments":{"type":"boolean"},"onlyCommentsNewerThan":{"type":"string"},"apifyCompatible":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"residentialFallback":{"type":"boolean"}},"deepmine/google-maps-reviews-scraper":{"startUrls":{"type":"array"},"placeIds":{"type":"array"},"maxReviews":{"type":"integer","min":0},"reviewsSort":{"type":"string"},"reviewsStartDate":{"type":"string"},"reviewsEndDate":{"type":"string"},"reviewsFilterString":{"type":"string"},"reviewsMaxStars":{"type":"integer","min":0,"max":5},"reviewsMinStars":{"type":"integer","min":0,"max":5},"searchStringsArray":{"type":"array"},"locationQuery":{"type":"string"},"maxCrawledPlacesPerSearch":{"type":"integer","min":0},"reviewsOrigin":{"type":"string","enum":["all","google"]},"personalData":{"type":"boolean"},"language":{"type":"string"},"proxyConfiguration":{"type":"object"}},"deepmine/google-maps-scraper":{"searchStringsArray":{"type":"array"},"locationQuery":{"type":"string"},"maxCrawledPlacesPerSearch":{"type":"integer","min":0},"scrapeContacts":{"type":"boolean"},"scrapePlaceDetailPage":{"type":"boolean"},"language":{"type":"string"},"languages":{"type":"array"},"categoryFilterWords":{"type":"array"},"searchMatching":{"type":"string","enum":["all","only_includes","only_exact"]},"placeMinimumStars":{"type":"string","enum":["","two","twoAndHalf","three","threeAndHalf","four","fourAndHalf"]},"website":{"type":"string","enum":["allPlaces","withWebsite","withoutWebsite"]},"skipClosedPlaces":{"type":"boolean"},"categoryIds":{"type":"array"},"openNow":{"type":"boolean"},"priceLevels":{"type":"array"},"minPricePerPerson":{"type":"number","min":0},"maxPricePerPerson":{"type":"number","min":0},"onlyWithEmail":{"type":"boolean"},"onlyWithPhone":{"type":"boolean"},"enrichSocialProfiles":{"type":"boolean"},"verifyEmails":{"type":"boolean"},"companies":{"type":"array"},"maxResultsPerCompany":{"type":"integer","min":1},"minMatchScore":{"type":"number","min":0,"max":1},"startUrls":{"type":"array"},"placeIds":{"type":"array"},"countryCode":{"type":"string"},"city":{"type":"string"},"state":{"type":"string"},"county":{"type":"string"},"postalCode":{"type":"string"},"customGeolocation":{"type":"object"},"maxReviews":{"type":"integer","min":0},"reviewsSort":{"type":"string"},"reviewsStartDate":{"type":"string"},"reviewsEndDate":{"type":"string"},"reviewsFilterString":{"type":"string"},"reviewsOrigin":{"type":"string","enum":["all","google"]},"maxImages":{"type":"integer","min":0},"photosPerCategory":{"type":"integer","min":0,"max":10},"scrapeReviewsPersonalData":{"type":"boolean"},"includeRagMarkdown":{"type":"boolean"},"monitorMode":{"type":"boolean"},"onlyNewReviews":{"type":"boolean"},"monitorStateStore":{"type":"string"},"proxyConfiguration":{"type":"object"},"coverageMode":{"type":"string","enum":["standard","exhaustive"]}},"deepmine/google-search-scraper":{"queries":{"type":"array"},"maxPagesPerQuery":{"type":"integer","min":1},"maxResults":{"type":"integer","min":1},"site":{"type":"string"},"exactTerms":{"type":"string"},"excludeTerms":{"type":"string"},"fileType":{"type":"string"},"dateRange":{"type":"string"},"tbs":{"type":"string"},"includeUnfilteredResults":{"type":"boolean"},"countryCode":{"type":"string"},"languageCode":{"type":"string"},"pageType":{"type":"string","enum":["basic","full"]},"mobileResults":{"type":"boolean"},"resultsPerPage":{"type":"integer","min":1,"max":100},"uule":{"type":"string"},"includeAiOverview":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"maxConcurrency":{"type":"integer","min":1,"max":16}},"deepmine/instagram-profile-scraper":{"usernames":{"type":"array"},"includeLatestPosts":{"type":"boolean"},"includeReels":{"type":"boolean"},"maxResults":{"type":"integer","min":1},"includeStats":{"type":"boolean"},"includeAboutSection":{"type":"boolean"},"mode":{"type":"string"},"includeDetails":{"type":"boolean"},"includeProfileRecord":{"type":"boolean"},"includeVideoViews":{"type":"boolean"},"includeCompatibilityKeys":{"type":"boolean"},"includeContactDetails":{"type":"boolean"},"proxyConfiguration":{"type":"object"}},"deepmine/instagram-reels-search":{"keywords":{"type":"array"},"profiles":{"type":"array"},"reelUrls":{"type":"array"},"includeTranscript":{"type":"boolean"},"maxReelsPerProfile":{"type":"integer","min":1,"max":100000},"maxResultsPerKeyword":{"type":"integer","min":1},"sortBy":{"type":"string"},"includeRelatedTopics":{"type":"boolean"},"requireKeywordMatch":{"type":"boolean"},"includeDetails":{"type":"boolean"},"includeComments":{"type":"boolean"},"onlyPostsNewerThan":{"type":"string"},"skipPinnedPosts":{"type":"boolean"},"maxAgeDays":{"type":"integer","min":1,"max":36500},"minPlays":{"type":"integer","min":0},"minLikes":{"type":"integer","min":0},"minComments":{"type":"integer","min":0},"searchCreatorReels":{"type":"boolean"},"historyStore":{"type":"string"},"onlyNew":{"type":"boolean"},"maxResults":{"type":"integer","min":1},"includeVideoUrl":{"type":"boolean"},"keywordMatchMode":{"type":"string","enum":["smart","exact"]},"outputFormat":{"type":"string"},"query":{"type":"string"},"queries":{"type":"array"},"username":{"type":["string","array"]},"usernames":{"type":"array"},"directUrls":{"type":"array"},"proxyConfiguration":{"type":"object"}},"deepmine/instagram-scraper":{"resultsType":{"type":"string"},"directUrls":{"type":"array"},"resultsLimit":{"type":"integer","min":1},"onlyPostsNewerThan":{"type":"string"},"usernames":{"type":"array"},"hashtags":{"type":"array"},"search":{"type":"string"},"searchType":{"type":"string","enum":["hashtag","user","profile","place"]},"skipPinnedPosts":{"type":"boolean"},"sortCommentsBy":{"type":"string","enum":["NEWEST_FIRST","MOST_LIKED"]},"maxResults":{"type":"integer","min":1},"includeNestedComments":{"type":"boolean"},"includeTranscript":{"type":"boolean"},"addParentData":{"type":"boolean"},"searchLimit":{"type":"integer","min":1},"proxyConfiguration":{"type":"object"}},"deepmine/linkedin-jobs-search":{"searchUrls":{"type":"array"},"keywords":{"type":"string"},"location":{"type":"string"},"postedWithin":{"type":"string","enum":["pastHour","past24Hours","pastWeek","pastMonth","anyTime"]},"maxResults":{"type":"integer","min":1},"maxTotalResults":{"type":"integer","min":0},"includeDetails":{"type":"boolean"},"fastMode":{"type":"boolean"},"includeCompanyDetails":{"type":"boolean"},"sortBy":{"type":"string","enum":["relevance","newest","relevant","recent"]},"employmentTypes":{"type":"array","itemsEnum":["Full-time","Part-time","Contract","Temporary","Internship","Volunteer","Other"]},"experienceLevels":{"type":"array","itemsEnum":["Internship","Entry level","Associate","Mid-Senior level","Director","Executive","Not Applicable","1","2","3","4","5","6"]},"workplaceTypes":{"type":"array","itemsEnum":["On-site","Hybrid","Remote"]},"industries":{"type":"array"},"minSalary":{"type":"string"},"requireSalary":{"type":"boolean"},"requireJobPoster":{"type":"boolean"},"excludeStaffingAgencies":{"type":"boolean"},"easyApply":{"type":"boolean"},"under10Applicants":{"type":"boolean"},"distance":{"type":"integer","min":0,"max":100},"titleIncludes":{"type":"array"},"titleExcludes":{"type":"array"},"excludeCompanies":{"type":"array"},"moreKeywords":{"type":"array"},"moreLocations":{"type":"array"},"companies":{"type":"array"},"companyUrls":{"type":"array"},"jobUrls":{"type":"array"},"includeHtml":{"type":"boolean"},"includeSimilarJobs":{"type":"boolean"},"matchKeywords":{"type":"array"},"skipJobIds":{"type":"array"},"monitorName":{"type":"string"},"monitorFirstRun":{"type":"string","enum":["deliver","baseline"]},"geoId":{"type":"string"},"outputCompatibility":{"type":"string","enum":["auto","native","curious_coder","valig","bebity","kaix"]},"proxyConfiguration":{"type":"object"}},"deepmine/meta-ad-library":{"startUrls":{"type":"array"},"searchQueries":{"type":"array"},"advertisers":{"type":"array"},"country":{"type":"string"},"maxAdsPerQuery":{"type":"integer","min":0},"includeAdDetails":{"type":"boolean"},"enrichStores":{"type":"boolean"},"onlyNewAds":{"type":"boolean"},"includeAboutPage":{"type":"boolean"},"includeTotalActiveAds":{"type":"boolean"},"onlyTotal":{"type":"boolean"},"adIds":{"type":"array"},"sortBy":{"type":"string"},"activeStatus":{"type":"string"},"mediaType":{"type":"string"},"adType":{"type":"string"},"countries":{"type":"array"},"contentLanguages":{"type":"array"},"publisherPlatforms":{"type":"array","itemsEnum":["facebook","instagram","messenger","audience_network","threads","whatsapp"]},"exactPhrase":{"type":"boolean"},"dateFrom":{"type":"string"},"dateTo":{"type":"string"},"outputFormat":{"type":"string"},"proxyConfiguration":{"type":"object"},"monitorHistoryStore":{"type":"string"}},"deepmine/reddit-api":{"startUrls":{"type":"array"},"searches":{"type":"array"},"searchType":{"type":"string","enum":["posts","comments","communities","users"]},"includeComments":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1,"max":100000},"maxItemsPerSource":{"type":"integer","min":1,"max":100000},"maxResults":{"type":"integer","min":1,"max":10000000},"subreddits":{"type":"array"},"sort":{"type":"string"},"time":{"type":"string","enum":["hour","day","week","month","year","all"]},"users":{"type":"array"},"userContent":{"type":"array","itemsEnum":["profile","posts","comments"]},"searchSort":{"type":"string","enum":["relevance","new","top","comments","hot"]},"searchTime":{"type":"string","enum":["hour","day","week","month","year","all"]},"withinSubreddit":{"type":"string"},"matchMode":{"type":"string","enum":["any","all","phrase"]},"maximizeCoverage":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"minScore":{"type":"integer","min":-100000,"max":10000000},"includeNSFW":{"type":"boolean"},"commentDepth":{"type":"integer","min":1,"max":10},"commentSort":{"type":"string","enum":["confidence","top","new","controversial","old","qa"]},"includeCommunityRules":{"type":"boolean"},"outputFormat":{"type":"string","enum":["json","rag_markdown"]},"proxyConfiguration":{"type":"object"}},"deepmine/reddit-scraper":{"startUrls":{"type":"array"},"searches":{"type":"array"},"maxResults":{"type":"integer","min":1},"maxItemsPerSource":{"type":"integer","min":1,"max":100000},"includeComments":{"type":"boolean"},"subreddits":{"type":"array"},"sort":{"type":"string","enum":["","hot","new","top","rising","controversial","relevance","comments"]},"time":{"type":"string","enum":["hour","day","week","month","year","all"]},"users":{"type":"array"},"userContent":{"type":"array","itemsEnum":["profile","posts","comments"]},"searchType":{"type":"string","enum":["posts","comments","communities","users","media"]},"searchSort":{"type":"string","enum":["relevance","new","top","comments","hot"]},"searchTime":{"type":"string","enum":["hour","day","week","month","year","all"]},"withinSubreddit":{"type":"string"},"matchMode":{"type":"string","enum":["any","all","phrase"]},"maximizeCoverage":{"type":"boolean"},"maxCommentsPerPost":{"type":"integer","min":1,"max":100000},"commentDepth":{"type":"integer","min":1,"max":10},"commentSort":{"type":"string","enum":["confidence","top","new","controversial","old","qa","best"]},"nestedComments":{"type":"boolean"},"commentContextMode":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"onlyCommentsNewerThan":{"type":"string"},"minScore":{"type":"integer","min":-100000,"max":10000000},"includeNSFW":{"type":"boolean"},"flair":{"type":"string"},"minComments":{"type":"integer","min":0},"maxNumComments":{"type":"integer","min":0},"moderatorsOnly":{"type":"boolean"},"filterKeywords":{"type":"array"},"excludeKeywords":{"type":"array"},"filterKeywordMode":{"type":"string","enum":["any","all","titleOnly","exactPhrase"]},"includeSentiment":{"type":"boolean"},"includeLeadIntent":{"type":"boolean"},"fastMode":{"type":"boolean"},"monitorMode":{"type":"boolean"},"onlyNewPosts":{"type":"boolean"},"outputFormat":{"type":"string","enum":["standard","rag_markdown","default","jsonl-finetune","auto","native","trudax","rag-markdown"]},"includeCommunityRules":{"type":"boolean"},"includeCommunityInfo":{"type":"boolean"},"proxyConfiguration":{"type":"object"}},"deepmine/tiktok-comments-scraper":{"videos":{"type":"array"},"maxCommentsPerVideo":{"type":"integer","min":1},"includeReplies":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"commenterProfiles":{"type":"boolean"},"profiles":{"type":"array"},"videosPerProfile":{"type":"integer","min":1},"profileSorting":{"type":"string","enum":["latest","popular","oldest"]},"profileSections":{"type":"array","itemsEnum":["videos","reposts"]},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"excludePinnedPosts":{"type":"boolean"},"hashtags":{"type":"array"},"videosPerHashtag":{"type":"integer","min":1},"maxItems":{"type":"integer","min":0},"proxyConfiguration":{"type":"object"},"outputFormat":{"type":"string"}},"deepmine/tiktok-scraper":{"startUrls":{"type":"array"},"hashtags":{"type":"array"},"profiles":{"type":"array"},"searchQueries":{"type":"array"},"searchType":{"type":"string"},"maxProfilesPerQuery":{"type":"integer","min":0},"resultsPerInput":{"type":"integer","min":1},"includeSubtitles":{"type":"boolean"},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"sortOrder":{"type":"string","enum":["relevance","mostRecent","mostViews","mostLikes"]},"datePosted":{"type":"string"},"profileSorting":{"type":"string","enum":["latest","popular","oldest"]},"profileSections":{"type":"array","itemsEnum":["videos","reposts","stories"]},"excludePinnedPosts":{"type":"boolean"},"minLikes":{"type":"integer","min":0},"maxLikes":{"type":"integer","min":0},"minPlays":{"type":"integer","min":0},"maxPlays":{"type":"integer","min":0},"maxPostsPerAuthor":{"type":"integer","min":0},"uniqueAuthors":{"type":"boolean"},"maxCommentsPerVideo":{"type":"integer","min":0,"max":500},"includeReplies":{"type":"boolean"},"maxRepliesPerComment":{"type":"integer","min":0},"scrapeAdditionalAuthorMeta":{"type":"boolean"},"includeVideoCountry":{"type":"boolean"},"onlyNewVideos":{"type":"boolean"},"monitorStateStore":{"type":"string"},"monitorKey":{"type":"string"},"monitorMode":{"type":"boolean"},"continueFromLastRun":{"type":"boolean"},"outputFormat":{"type":"string"},"includeRagMarkdown":{"type":"boolean"},"fields":{"type":"array"},"shouldDownloadVideos":{"type":"boolean"},"shouldDownloadCovers":{"type":"boolean"},"shouldDownloadSlideshowImages":{"type":"boolean"},"videoKvStoreIdOrName":{"type":"string"},"extractSubtitles":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"proxyCountryCode":{"type":"string"}},"deepmine/tiktok-search-api":{"keywords":{"type":"array"},"searchMode":{"type":"string"},"videoUrls":{"type":"array"},"hashtags":{"type":"array"},"musicIds":{"type":"array"},"soundUrls":{"type":"array"},"expandRelated":{"type":"boolean"},"commentsPerPost":{"type":"integer","min":0,"max":100},"includeAuthorProfile":{"type":"boolean"},"exactHashtagOnly":{"type":"boolean"},"expandRelatedSearches":{"type":"boolean"},"maxVideosPerKeyword":{"type":"integer","min":1},"sortOrder":{"type":"string"},"datePosted":{"type":"string"},"includePhotoPosts":{"type":"boolean"},"includeTranscripts":{"type":"boolean"},"transcriptLanguage":{"type":"string"},"uniqueAuthors":{"type":"boolean"},"maxVideosPerAuthor":{"type":"integer","min":1},"maxVideosTotal":{"type":"integer","min":1},"minLikes":{"type":"integer","min":0},"maxLikes":{"type":"integer","min":0},"minPlays":{"type":"integer","min":0},"maxPlays":{"type":"integer","min":0},"minComments":{"type":"integer","min":0},"maxComments":{"type":"integer","min":0},"minShares":{"type":"integer","min":0},"maxShares":{"type":"integer","min":0},"postedAfter":{"type":"string"},"postedBefore":{"type":"string"},"outputFormat":{"type":"string"},"includeRagMarkdown":{"type":"boolean"}},"deepmine/youtube-scraper":{"startUrls":{"type":"array"},"searchQueries":{"type":"array"},"maxResults":{"type":"integer","min":0},"maxResultsShorts":{"type":"integer","min":0},"maxResultStreams":{"type":"integer","min":0},"fastMode":{"type":"boolean"},"exactComments":{"type":"boolean"},"oldestPostDate":{"type":"string"},"newestPostDate":{"type":"string"},"language":{"type":"string"},"country":{"type":"string"},"sortVideosBy":{"type":"string","enum":["NEWEST","POPULAR","OLDEST"]},"sortingOrder":{"type":"string","enum":["relevance","date","views","rating"]},"dateFilter":{"type":"string","enum":["hour","today","week","month","year"]},"lengthFilter":{"type":"string","enum":["under4","between420","plus20"]},"videoType":{"type":"string"},"searchFeatures":{"type":"array","itemsEnum":["isLive","is4K","isHD","hasSubtitles","hasCC","is360","isVR180","is3D","isHDR","hasLocation","isBought"]},"channels":{"type":"array"},"sortChannelShortsBy":{"type":"string"},"subtitlesMode":{"type":"string","enum":["NONE","ALWAYS_SUBTITLES"]},"subtitlesLanguage":{"type":"string"},"subtitlesFormat":{"type":"string","enum":["srt","vtt","xml","plaintext"]},"preferAutoGeneratedSubtitles":{"type":"boolean"},"proxyConfiguration":{"type":"object"},"aiVideoDescription":{"type":"boolean"},"aiVideoSummary":{"type":"boolean"},"saveSubsToKVS":{"type":"boolean"},"outputFormat":{"type":"string","enum":["json","rag_markdown"]}},"deepmine/youtube-transcript-scraper":{"urls":{"type":"array"},"searchQueries":{"type":"array"},"maxVideos":{"type":"integer","min":1,"max":10000},"languages":{"type":"array"},"translation":{"type":"string","enum":["machine","youtube","none"]},"outputFormat":{"type":"string"},"captionType":{"type":"string"},"searchShortsOnly":{"type":"boolean"},"publishedAfter":{"type":"string"},"publishedBefore":{"type":"string"},"includeEngagement":{"type":"boolean"},"includeWordTimings":{"type":"boolean"},"maxConcurrency":{"type":"integer","min":1,"max":32},"proxyConfiguration":{"type":"object"}}},"schemasChecked":"Live default builds read on 2026-12-25"};
// END PAIRS

export const VERSION = PAIRS.version || '0.0.0';

// ----------------------------------------------------------------------------------------------- small helpers

const hasOwn = (o, k) => o !== null && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k);
const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const clone = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
const canon = (v) => JSON.stringify(v);

function meaningful(v) {
  if (v === undefined || v === null || v === '' || v === false || v === 0) return false;
  if (Array.isArray(v)) return v.length > 0;
  if (isObj(v)) return Object.keys(v).length > 0;
  return true;
}

function asList(v) {
  if (v === undefined || v === null) return [];
  return Array.isArray(v) ? v : [v];
}

function appendUnique(list, items) {
  const seen = new Set(list.map(canon));
  for (const item of items) {
    const key = canon(item);
    if (!seen.has(key)) {
      seen.add(key);
      list.push(item);
    }
  }
  return list;
}

export function getPath(obj, path) {
  let cur = obj;
  for (const part of path.split('.')) {
    if (!hasOwn(cur, part)) return undefined;
    cur = cur[part];
  }
  return cur;
}

function hasPath(obj, path) {
  return getPath(obj, path) !== undefined;
}

/** Set a dotted path, creating objects on the way. False when a non-object value blocks the path. */
function setPath(obj, path, value) {
  const parts = path.split('.');
  let cur = obj;
  for (const part of parts.slice(0, -1)) {
    if (!hasOwn(cur, part)) cur[part] = {};
    else if (!isObj(cur[part])) return false;
    cur = cur[part];
  }
  cur[parts[parts.length - 1]] = value;
  return true;
}

function floorHalf(x) {
  return Math.floor(x + 0.5);
}

// ------------------------------------------------------------------------------------------------------ dates

const ISO_RE = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?)?\s*(Z|[+-]\d{2}:?\d{2})?$/i;

/** Milliseconds since 1970 for an ISO 8601 date or date-time (no zone means UTC), or null. */
export function isoToMs(text) {
  if (typeof text !== 'string') return null;
  const m = ISO_RE.exec(text.trim());
  if (!m) return null;
  const [, y, mo, d, h = '0', mi = '0', s = '0', frac = '', zone = 'Z'] = m;
  if (+y < 1000 || +mo < 1 || +mo > 12 || +d < 1 || +d > 31) return null;
  let ms = Date.UTC(+y, +mo - 1, +d, +h, +mi, +s) + Number((frac + '000').slice(0, 3));
  if (zone.toUpperCase() !== 'Z') {
    const sign = zone[0] === '-' ? -1 : 1;
    const digits = zone.slice(1).replace(':', '');
    ms -= sign * (Number(digits.slice(0, 2)) * 60 + Number(digits.slice(2, 4))) * 60000;
  }
  return Number.isFinite(ms) ? ms : null;
}

function pad(n, width = 2) {
  return String(n).padStart(width, '0');
}

/** ISO text for a millisecond time: 2026-02-11T12:35:54.000Z (millis) or 2026-02-11T12:35:54Z. */
export function msToIso(ms, millis = true) {
  const d = new Date(ms);
  const base = `${pad(d.getUTCFullYear(), 4)}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}T${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())}`;
  return millis ? `${base}.${pad(d.getUTCMilliseconds(), 3)}Z` : `${base}Z`;
}

// ---------------------------------------------------------------------------------------------------- money

const SYMBOLS = {
  USD: '$', CAD: '$', AUD: '$', MXN: '$', EUR: '€', GBP: '£', JPY: '¥', INR: '₹', BRL: 'R$', SGD: 'S$',
  SEK: 'kr', PLN: 'zł', TRY: '₺', AED: 'AED', SAR: 'SAR', EGP: 'EGP', ZAR: 'R',
};
const CODES = { '$': 'USD', '€': 'EUR', '£': 'GBP', '¥': 'JPY', '₹': 'INR', 'R$': 'BRL', 'S$': 'SGD', kr: 'SEK', 'zł': 'PLN', '₺': 'TRY', R: 'ZAR' };

/** A number as plain text the way JSON writes it: 1.5 stays "1.5", 2 stays "2". */
function numText(v) {
  if (typeof v === 'number' && Number.isFinite(v)) return String(v);
  return typeof v === 'string' ? v : null;
}

function textNum(v) {
  if (typeof v === 'number') return v;
  if (typeof v === 'string' && v.trim() !== '' && Number.isFinite(Number(v))) return Number(v);
  return null;
}

function moneyText(v) {
  if (!isObj(v) || typeof v.value !== 'number') return v === undefined ? undefined : null;
  const cents = floorHalf(v.value * 100);
  const sign = cents < 0 ? '-' : '';
  const abs = Math.abs(cents);
  const symbol = v.currency === null || v.currency === undefined ? '' : String(v.currency);
  return `${sign}${symbol}${Math.floor(abs / 100)}.${pad(abs % 100)}`;
}

// ------------------------------------------------------------------------------------------------ transforms

/** Each transform: fwd turns our value into the other Actor's, rev turns it back (null when there is no way back). */
const T = {
  identity: { fwd: (v) => v, rev: (v) => v },
  nullToList: { fwd: (v) => (v === null ? [] : v), rev: (v) => v },
  nullToEmpty: { fwd: (v) => (v === null ? '' : v), rev: (v) => v },
  emptyList: { fwd: () => [], rev: null },
  toList: { fwd: (v) => (v === null ? null : asList(v)), rev: (v) => v },
  firstOfList: { fwd: (v) => (Array.isArray(v) ? (v.length ? v[0] : undefined) : v), rev: (v) => (v === null ? null : [v]) },
  isTrue: { fwd: (v) => v === true, rev: (v) => v },
  alwaysTrue: { fwd: () => true, rev: null },
  lower: { fwd: (v) => (typeof v === 'string' ? v.toLowerCase() : v), rev: (v) => v },
  toText: { fwd: (v) => (typeof v === 'number' ? String(v) : v), rev: (v) => (typeof v === 'string' && /^\d+$/.test(v) ? Number(v) : v) },
  urlObjects: {
    fwd: (v) => asList(v).map((u) => (typeof u === 'string' ? { url: u.trim() } : u)).filter((u) => isObj(u) && u.url),
    rev: (v) => asList(v).map((u) => (isObj(u) ? u.url : u)).filter((u) => typeof u === 'string' && u),
  },
  linesToList: {
    fwd: (v) => asList(v).flatMap((q) => (typeof q === 'string' ? q.split(/\r?\n/) : [String(q)])).map((q) => q.trim()).filter(Boolean),
    rev: (v) => asList(v).join('\n'),
  },
  qdr: {
    fwd: (v) => (typeof v === 'string' && /^[hdwmy]\d*$/.test(v.trim()) ? `qdr:${v.trim()}` : undefined),
    rev: (v) => (typeof v === 'string' && /^qdr:[hdwmy]\d*$/.test(v) ? v.slice(4) : undefined),
  },
  isoMillis: {
    fwd: (v) => { const ms = isoToMs(v); return ms === null ? v : msToIso(ms, true); },
    rev: (v) => { const ms = isoToMs(v); return ms === null ? v : msToIso(ms, false); },
  },
  isoToEpoch: {
    fwd: (v) => { const ms = isoToMs(v); return ms === null ? null : Math.floor(ms / 1000); },
    rev: (v) => (typeof v === 'number' ? msToIso(v * 1000, false) : null),
  },
  dateOnly: {
    fwd: (v) => { const ms = isoToMs(v); return ms === null ? v : msToIso(ms, true).slice(0, 10); },
    rev: (v) => { const ms = isoToMs(v); return ms === null ? v : msToIso(ms, true); },
  },
  pctToFraction: {
    fwd: (v) => (typeof v === 'number' ? v / 100 : null),
    rev: (v) => (typeof v === 'number' ? floorHalf(v * 100) : null),
  },
  igType: {
    fwd: (v) => ({ reel: 'Video', video: 'Video', clips: 'Video', image: 'Image', photo: 'Image', carousel: 'Sidecar', sidecar: 'Sidecar', album: 'Sidecar' })[typeof v === 'string' ? v.toLowerCase() : ''] ?? v,
    rev: (v) => ({ Video: 'reel', Image: 'image', Sidecar: 'carousel' })[v] ?? v,
  },
  tiktokProfileUrl: {
    fwd: (v) => (typeof v === 'string' && v ? `https://www.tiktok.com/@${v.replace(/^@/, '')}` : null),
    rev: (v) => (typeof v === 'string' ? v.replace(/^https?:\/\/(www\.)?tiktok\.com\/@/, '').replace(/[/?#].*$/, '') : v),
  },
  prefixAt: {
    fwd: (v) => (v === null ? [] : asList(v).map((u) => (typeof u === 'string' && !u.startsWith('@') ? `@${u}` : u))),
    rev: (v) => asList(v).map((u) => (typeof u === 'string' ? u.replace(/^@/, '') : u)),
  },
  clockworksSubtitles: {
    fwd: (v) => asList(v).map((t) => ({
      language: t?.language ?? null,
      downloadLink: t?.downloadLink ?? null,
      tiktokLink: t?.downloadLink ?? null,
      source: ({ Auto: 'ASR', Translated: 'MT' })[t?.source] ?? null,
    })),
    rev: (v) => asList(v).map((t) => ({
      language: t?.language ?? null,
      source: ({ ASR: 'Auto', MT: 'Translated' })[t?.source] ?? null,
      downloadLink: t?.downloadLink ?? t?.tiktokLink ?? null,
    })),
  },
  clockworksMentions: {
    fwd: (v) => asList(v).map((u) => ({ id: u?.userId ?? null, name: u?.username ?? null, profileUrl: u?.profileUrl ?? null, secUid: u?.secUid ?? null })),
    rev: (v) => asList(v).map((u) => ({ userId: u?.id ?? null, username: u?.name ?? null, profileUrl: u?.profileUrl ?? null, secUid: u?.secUid ?? null })),
  },
  salaryInfo: {
    fwd: (v) => (typeof v === 'string' && v.trim() ? v.split(' - ').map((s) => s.trim()).filter(Boolean) : []),
    rev: (v) => (Array.isArray(v) && v.length ? v.join(' - ') : null),
  },
  applyType: {
    fwd: (v) => (v === true ? 'EASY_APPLY' : v === false ? 'EXTERNAL' : null),
    rev: (v) => (v === 'EASY_APPLY' ? true : typeof v === 'string' ? false : null),
  },
  parseJson: {
    fwd: (v) => { if (typeof v !== 'string') return v === undefined ? undefined : v; try { return JSON.parse(v); } catch { return null; } },
    rev: (v) => (v === null ? null : JSON.stringify(v)),
  },
  asinObjects: {
    fwd: (v) => (Array.isArray(v) ? v.map((a) => (typeof a === 'string' ? { asin: a } : a)) : v),
    rev: (v) => (Array.isArray(v) ? v.map((a) => (isObj(a) ? a.asin : a)) : v),
  },
  currencyCode: { fwd: (v) => (typeof v === 'string' ? (CODES[v] ?? v) : v), rev: null },
  anyTrue: {
    fwd: (v) => (isObj(v) ? Object.values(v).some((x) => x === true) : v === true),
    rev: (v) => (v === true ? { facebooks: true, instagrams: true, youtubes: true, tiktoks: true, twitters: true } : undefined),
  },
  pintoSegments: {
    fwd: (v) => (Array.isArray(v)
      ? v.filter(isObj).map((seg) => ({ start: numText(seg.start), dur: numText(firstSet(seg.duration, seg.dur)), text: seg.text ?? null }))
      : v),
    rev: (v) => (Array.isArray(v)
      ? v.filter(isObj).map((seg) => ({ start: textNum(seg.start), duration: textNum(seg.dur), text: seg.text ?? null }))
      : v),
  },
  moneyText: { fwd: moneyText, rev: null },
  // parameterized transforms ({fn, ...options})
  itemsMap: {
    fwd: (v, o) => (Array.isArray(v) ? v.map((it) => mapKeys(it, o.map, false)) : v),
    rev: (v, o) => (Array.isArray(v) ? v.map((it) => mapKeys(it, o.map, true)) : v),
  },
  itemsWrap: {
    fwd: (v, o) => (v === null ? [] : asList(v).map((s) => (typeof s === 'string' ? { [o.key]: s } : s))),
    rev: (v, o) => asList(v).map((it) => (isObj(it) ? it[o.key] ?? null : it)),
  },
  money: {
    row: true,
    fwd: (row, o) => {
      const value = row[o.value];
      if (value === undefined) return undefined;
      if (value === null) return null;
      const code = row[o.currency];
      return { value, currency: typeof code === 'string' ? (SYMBOLS[code] ?? code) : null };
    },
    rev: null,
  },
  serpQuery: {
    row: true,
    fwd: (row) => (row.searchQuery === undefined ? undefined : {
      term: row.searchQuery,
      url: row.searchUrl ?? null,
      device: 'DESKTOP',
      page: row.page ?? 1,
      type: 'SEARCH',
      domain: 'google.com',
      countryCode: typeof row.countryCode === 'string' ? row.countryCode.toUpperCase() : null,
      languageCode: row.languageCode ?? null,
      locationUule: null,
    }),
    rev: null,
  },
};

function mapKeys(item, map, reverse) {
  if (!isObj(item)) return item;
  const out = {};
  for (const [theirs, ours] of Object.entries(map)) {
    const [from, to] = reverse ? [theirs, ours] : [ours, theirs];
    if (hasOwn(item, from)) out[to] = item[from];
  }
  return out;
}

function transformOf(spec) {
  if (spec === undefined || spec === null) return { t: T.identity, o: {} };
  const name = typeof spec === 'string' ? spec : spec.fn;
  const t = T[name];
  if (!t) throw new Error(`Unknown transform: ${name}`);
  return { t, o: typeof spec === 'string' ? {} : spec };
}

// ----------------------------------------------------------------------------------------------- pair lookup

export function listPairs() {
  return Object.entries(PAIRS.pairs || {}).map(([id, p]) => ({ id, rival: p.rival, ours: p.ours, targets: p.targets || [p.ours] }));
}

export function getPair(pairId) {
  const pair = PAIRS.pairs && PAIRS.pairs[pairId];
  if (!pair) throw new Error(`Unknown pair "${pairId}". Known pairs: ${Object.keys(PAIRS.pairs || {}).join(', ')}`);
  return pair;
}

function rulesFor(pair, target, reverse) {
  const main = pair.input.rules || [];
  const extra = (target && pair.input.targetRules && pair.input.targetRules[target]) || [];
  if (target && !(pair.targets || [pair.ours]).includes(target)) {
    throw new Error(`Target ${target} is not offered for ${pair.rival}. Use one of: ${(pair.targets || [pair.ours]).join(', ')}`);
  }
  return reverse ? [extra, main] : [main, extra];
}

// ------------------------------------------------------------------------------------------- input specials

function firstSet(...values) {
  return values.find((v) => v !== undefined && v !== null);
}

const LI_WORKPLACE = { 1: 'On-site', 2: 'Remote', 3: 'Hybrid' };
const LI_JOB_TYPE = { F: 'Full-time', P: 'Part-time', C: 'Contract', T: 'Temporary', I: 'Internship', V: 'Volunteer', O: 'Other' };
const LI_EXPERIENCE = { 1: 'Internship', 2: 'Entry level', 3: 'Associate', 4: 'Mid-Senior level', 5: 'Director', 6: 'Executive' };
const LI_WINDOW = { r3600: 'pastHour', r86400: 'past24Hours', r604800: 'pastWeek', r2592000: 'pastMonth' };
const invert = (m) => Object.fromEntries(Object.entries(m).map(([k, v]) => [v, k]));

/** Form-decoding like Python's unquote_plus: a broken %-escape is kept as typed instead of throwing. */
function decodeLoose(text) {
  return text.replace(/\+/g, ' ').replace(/(%[0-9a-fA-F]{2})+/g, (run) => {
    try { return decodeURIComponent(run); } catch { return run; }
  });
}

function urlParamPairs(list) {
  const pairs = [];
  for (const item of asList(list)) {
    if (typeof item === 'string') {
      for (const part of item.replace(/^[?&]+/, '').split('&')) {
        if (!part) continue;
        const i = part.indexOf('=');
        const k = decodeLoose(i < 0 ? part : part.slice(0, i)).trim();
        const v = decodeLoose(i < 0 ? '' : part.slice(i + 1)).trim();
        pairs.push([k, v]);
      }
    } else if (isObj(item)) {
      const name = firstSet(item.key, item.name);
      if (name !== undefined && item.value !== undefined && item.value !== null) pairs.push([String(name).trim(), String(item.value).trim()]);
      else for (const [k, v] of Object.entries(item)) if (v !== null && v !== undefined) pairs.push([k.trim(), String(v).trim()]);
    }
  }
  return pairs.filter(([, v]) => v !== '');
}

function setIfOpen(out, key, value, warn, from) {
  if (hasOwn(out, key) && canon(out[key]) !== canon(value)) {
    warn(from, `${key} was already given, so the value from ${from} was not used.`);
    return;
  }
  out[key] = value;
}

const SPECIALS_IN = {
  apifyCompatibleOn: {
    // Apify Facebook Posts Scraper rows: ask for the same row shape unless the input already decides.
    fwd(src, out) {
      if (!hasOwn(src, 'apifyCompatible') && !hasOwn(out, 'apifyCompatible')) out.apifyCompatible = true;
    },
    rev(src) {
      delete src.apifyCompatible;
    },
  },
  igReelUsernames: {
    fwd(src, out) {
      if (!hasOwn(src, 'username')) return;
      const value = src.username;
      delete src.username;
      for (const raw of asList(value)) {
        if (typeof raw !== 'string' || !raw.trim()) continue;
        const entry = raw.trim();
        const key = /instagram\.com\/(reel|reels|p)\//i.test(entry) ? 'reelUrls' : 'profiles';
        out[key] = appendUnique(asList(out[key]).slice(), [entry]);
      }
    },
    rev(src, out) {
      const names = [...asList(src.profiles), ...asList(src.reelUrls)];
      delete src.profiles;
      delete src.reelUrls;
      if (names.length) out.username = names;
    },
  },
  repliesSwitch: {
    fwd(src, out) {
      if (typeof src.maxRepliesPerComment === 'number' && src.maxRepliesPerComment > 0 && !hasOwn(out, 'includeReplies')) out.includeReplies = true;
    },
    rev(src) {
      if (src.includeReplies === false) src.maxRepliesPerComment = 0;
      delete src.includeReplies;
    },
  },
  linkedinUrls: {
    fwd(src, out) {
      if (!hasOwn(src, 'urls')) return;
      const urls = T.urlObjects.rev(src.urls);
      delete src.urls;
      for (const url of urls) {
        const key = /\/jobs\/view\/|\/jobs-guest\/|^\d+$/.test(url) ? 'jobUrls' : /\/company\//.test(url) ? 'companyUrls' : 'searchUrls';
        out[key] = appendUnique(asList(out[key]).slice(), [url]);
      }
    },
    rev(src, out) {
      const urls = [...asList(src.searchUrls), ...asList(src.jobUrls), ...asList(src.companyUrls)];
      delete src.searchUrls;
      delete src.jobUrls;
      delete src.companyUrls;
      if (urls.length) out.urls = urls;
    },
  },
  rivalHtmlOn: {
    fwd(src, out) {
      if (!hasOwn(src, 'includeHtml') && !hasOwn(out, 'includeHtml')) out.includeHtml = true;
    },
    rev(src) {
      if (src.includeHtml === true) delete src.includeHtml;
    },
  },
  linkedinUrlParams: {
    fwd(src, out, warn) {
      if (hasOwn(src, 'urlPath')) {
        const path = src.urlPath;
        delete src.urlPath;
        if (typeof path === 'string' && path.trim() && !/^\/jobs(\/search)?\/?$/.test(path.trim())) {
          warn('urlPath', `Only the standard job search is read; ${path} was not used.`);
        }
      }
      if (!hasOwn(src, 'urlParam')) return;
      const pairs = urlParamPairs(src.urlParam);
      delete src.urlParam;
      const codes = (v, table) => v.split(',').map((c) => table[c.trim()]).filter(Boolean);
      const join = (key, values) => { if (values.length) out[key] = appendUnique(asList(out[key]).slice(), values); };
      for (const [k, v] of pairs) {
        if (k === 'keywords' || k === 'location' || k === 'geoId') setIfOpen(out, k, v, warn, `urlParam ${k}`);
        else if (k === 'f_TPR') { if (LI_WINDOW[v]) setIfOpen(out, 'postedWithin', LI_WINDOW[v], warn, 'urlParam f_TPR'); else warn('urlParam', `f_TPR=${v} is not one of LinkedIn's time windows and was not used.`); }
        else if (k === 'f_WT') join('workplaceTypes', codes(v, LI_WORKPLACE));
        else if (k === 'f_JT') join('employmentTypes', codes(v, LI_JOB_TYPE));
        else if (k === 'f_E') join('experienceLevels', codes(v, LI_EXPERIENCE));
        else if (k === 'f_C') join('companies', v.split(',').map((s) => s.trim()).filter(Boolean));
        else if (k === 'f_SB2') setIfOpen(out, 'minSalary', v, warn, 'urlParam f_SB2');
        else if (k === 'distance') setIfOpen(out, 'distance', /^\d+(\.0)?$/.test(v) ? Number(v) : v, warn, 'urlParam distance');
        else if (k === 'f_AL') { if (v.toLowerCase() === 'true') setIfOpen(out, 'easyApply', true, warn, 'urlParam f_AL'); }
        else if (k === 'f_EA') { if (v.toLowerCase() === 'true') setIfOpen(out, 'under10Applicants', true, warn, 'urlParam f_EA'); }
        else if (k === 'sortBy') { const s = { DD: 'newest', R: 'relevance' }[v.toUpperCase()]; if (s) setIfOpen(out, 'sortBy', s, warn, 'urlParam sortBy'); }
        else warn('urlParam', `${k}=${v} has no equivalent and was not used.`);
      }
    },
    rev(src, out) {
      const params = [];
      const back = (key, table) => {
        const inv = invert(table);
        const vals = asList(src[key]).map((v) => inv[v]).filter(Boolean);
        delete src[key];
        return vals;
      };
      const wt = back('workplaceTypes', LI_WORKPLACE);
      if (wt.length) params.push(`f_WT=${wt.join(',')}`);
      const jt = back('employmentTypes', LI_JOB_TYPE);
      if (jt.length) params.push(`f_JT=${jt.join(',')}`);
      const ex = back('experienceLevels', LI_EXPERIENCE);
      if (ex.length) params.push(`f_E=${ex.join(',')}`);
      if (src.sortBy === 'newest') params.push('sortBy=DD');
      delete src.sortBy;
      if (src.minSalary !== undefined && src.minSalary !== null) params.push(`f_SB2=${src.minSalary}`);
      delete src.minSalary;
      if (params.length) out.urlParam = params;
    },
  },
  trudaxSearchType: {
    fwd(src, out, warn) {
      const flags = { posts: 'searchPosts', comments: 'searchComments', communities: 'searchCommunities', users: 'searchUsers', media: 'searchMedia' };
      const given = Object.values(flags).some((f) => hasOwn(src, f));
      const on = Object.entries(flags).filter(([type, f]) => (type === 'posts' ? src[f] !== false : src[f] === true)).map(([type]) => type);
      for (const f of Object.values(flags)) delete src[f];
      if (src.ignoreStartUrls === true) delete src.startUrls;
      delete src.ignoreStartUrls;
      if (!given) return;
      const types = on.length ? on : ['posts'];
      if (types[0] !== 'posts' && !hasOwn(out, 'searchType')) out.searchType = types[0];
      if (types.length > 1) warn('searchType', `One kind of search runs at a time: ${types[0]} was kept. Run again with searchType ${types.slice(1).join(' or ')} for the rest.`);
    },
    rev(src, out) {
      if (!hasOwn(src, 'searchType')) return;
      const type = src.searchType;
      delete src.searchType;
      out.searchPosts = type === 'posts';
      const flag = { comments: 'searchComments', communities: 'searchCommunities', users: 'searchUsers', media: 'searchMedia' }[type];
      if (flag) out[flag] = true;
    },
  },
  trudaxComments: {
    fwd(src, out, warn) {
      const hasSkip = hasOwn(src, 'skipComments');
      const hasMax = hasOwn(src, 'maxComments');
      const skip = src.skipComments;
      const max = src.maxComments;
      delete src.skipComments;
      delete src.maxComments;
      if (!hasSkip && !hasMax) {
        warn('skipComments', 'The old scraper added 10 comments per post by default. Set includeComments to true to get them here.');
        return;
      }
      if (hasOwn(out, 'includeComments')) return;
      if (skip === true || (typeof max === 'number' && max <= 0)) {
        out.includeComments = false;
        return;
      }
      out.includeComments = true;
      out.maxCommentsPerPost = Math.min(typeof max === 'number' ? max : 10, 100000);
    },
    rev(src, out) {
      if (!hasOwn(src, 'includeComments')) return;
      out.skipComments = src.includeComments !== true;
      if (src.includeComments === true) out.maxComments = typeof src.maxCommentsPerPost === 'number' ? src.maxCommentsPerPost : 10;
      delete src.includeComments;
      delete src.maxCommentsPerPost;
    },
  },
  trudaxSort: {
    fwd(src, out, warn) {
      if (!hasOwn(src, 'sort')) return;
      const sort = src.sort;
      delete src.sort;
      if (typeof sort !== 'string' || !sort) return;
      const searches = [...asList(out.searches), ...asList(src.searches)].length > 0;
      const feeds = [...asList(out.startUrls), ...asList(src.startUrls), ...asList(src.subreddits)].length > 0;
      const searchable = ['relevance', 'hot', 'top', 'new', 'comments'].includes(sort);
      if (searches && searchable && !hasOwn(out, 'searchSort') && !hasOwn(src, 'searchSort')) out.searchSort = sort;
      if (searches && !searchable && !feeds) warn('sort', `Reddit search has no ${sort} order, so the default order is used.`);
      if ((!searches || feeds) && !hasOwn(out, 'sort')) out.sort = sort;
    },
    rev(src, out) {
      if (hasOwn(src, 'searchSort')) {
        if (!hasOwn(src, 'sort') && !hasOwn(out, 'sort')) out.sort = src.searchSort;
        delete src.searchSort;
      }
    },
  },
  searchTimeFromTime: {
    fwd(src, out) {
      const time = firstSet(out.time, src.time);
      const searches = [...asList(out.searches), ...asList(src.searches)];
      if (time !== undefined && time !== '' && searches.length && !hasOwn(out, 'searchTime') && !hasOwn(src, 'searchTime')) out.searchTime = time;
    },
    rev(src, out, warn, rule) {
      if (!hasOwn(src, 'searchTime')) return;
      const key = rule.timeKey || 'time';
      if (!hasOwn(src, 'time') && !hasOwn(out, key)) out[key] = src.searchTime;
      delete src.searchTime;
    },
  },
  googleQueries: {
    fwd(src, out, warn) {
      const quote = (w) => (/\s/.test(w) && !/^".*"$/.test(w) ? `"${w}"` : w);
      let queries = hasOwn(src, 'queries') ? T.linesToList.fwd(src.queries) : [];
      delete src.queries;
      if (src.forceExactMatch === true) queries = queries.map((q) => (/^".*"$/.test(q) ? q : `"${q}"`));
      delete src.forceExactMatch;
      const ops = [];
      for (const [key, op] of [['wordsInTitle', 'intitle'], ['wordsInText', 'intext'], ['wordsInUrl', 'inurl']]) {
        for (const w of asList(src[key])) if (typeof w === 'string' && w.trim()) ops.push(`${op}:${quote(w.trim())}`);
        delete src[key];
      }
      for (const [key, op] of [['afterDate', 'after'], ['beforeDate', 'before']]) {
        const v = src[key];
        delete src[key];
        if (typeof v !== 'string' || !v.trim()) continue;
        if (/^\d{4}-\d{2}-\d{2}$/.test(v.trim())) ops.push(`${op}:${v.trim()}`);
        else warn(key, `Only a fixed date such as 2026-01-31 can be used here; ${v} was not used.`);
      }
      if (ops.length) queries = queries.map((q) => `${q} ${ops.join(' ')}`);
      if (queries.length) out.queries = appendUnique(asList(out.queries).slice(), queries);
    },
    rev(src, out) {
      if (hasOwn(src, 'queries')) {
        out.queries = T.linesToList.rev(src.queries);
        delete src.queries;
      }
    },
  },
  youtubeTranscription: {
    fwd(src, out, warn) {
      const v = src.transcriptionAndSubtitle;
      if (v === 'TRANSCRIPTION_AS_FALLBACK' || v === 'ALWAYS_TRANSCRIBE') {
        delete src.transcriptionAndSubtitle;
        out.transcriptionAndSubtitle = 'ALWAYS_SUBTITLES';
        warn('transcriptionAndSubtitle', 'Speech to text is not offered. YouTube\'s own subtitles are returned where the video has them.');
      }
    },
    rev() {},
  },
};

// ------------------------------------------------------------------------------------------- input engine

function runRules(rules, src, out, warn, reverse) {
  for (const rule of rules) {
    if (rule.special) {
      const s = SPECIALS_IN[rule.special];
      if (!s) throw new Error(`Unknown special: ${rule.special}`);
      if (reverse) { if (s.rev) s.rev(src, out, warn, rule); } else s.fwd(src, out, warn, rule);
      continue;
    }
    if (reverse) {
      if (rule.reverse === false || rule.drop !== undefined) continue;
      if (rule.pass !== undefined) {
        if (hasOwn(src, rule.from) && !hasOwn(out, rule.from)) { out[rule.from] = src[rule.from]; delete src[rule.from]; }
        continue;
      }
      if (!hasOwn(src, rule.to)) continue;
      let v = src[rule.to];
      delete src[rule.to];
      if (v === null || v === undefined) continue;
      if (rule.transform) {
        const { t, o } = transformOf(rule.transform);
        if (t.rev) v = t.rev(v, o);
        if (v === undefined) continue;
      }
      if (rule.map) {
        const inv = {};
        for (const [theirs, ours] of Object.entries(rule.map)) if (!hasOwn(inv, canon(ours))) inv[canon(ours)] = theirs;
        if (!hasOwn(inv, canon(v))) { warn(rule.to, `${canon(v)} has no equivalent in ${rule.from} and was left out.`); continue; }
        v = inv[canon(v)];
      }
      if (hasOwn(out, rule.from)) continue;
      out[rule.from] = v;
      continue;
    }
    const k = rule.from;
    if (!hasOwn(src, k)) continue;
    let v = src[k];
    delete src[k];
    if (rule.drop !== undefined) { if (meaningful(v)) warn(k, rule.drop); continue; }
    if (rule.pass !== undefined) { if (!hasOwn(out, k)) out[k] = v; if (meaningful(v)) warn(k, rule.pass); continue; }
    if (v === null || v === undefined) continue;
    if (rule.dropValues && rule.dropValues.some((d) => canon(d) === canon(v))) continue;
    const given = v;
    if (rule.map) {
      if (typeof v !== 'string' || !hasOwn(rule.map, v)) { warn(k, `${canon(v)} has no equivalent and was left out.`); continue; }
      v = rule.map[v];
    }
    if (rule.transform) {
      const { t, o } = transformOf(rule.transform);
      v = t.fwd(v, o);
      if (v === undefined) { if (meaningful(given)) warn(k, `${canon(given)} could not be read and was left out.`); continue; }
    }
    if (rule.bounds && typeof v === 'number') {
      const [min, max] = rule.bounds;
      if (min !== null && v < min) { warn(k, `${v} means no limit there; it was left out so the default applies.`); continue; }
      if (max !== null && v > max) { warn(k, `${v} is above the ${max} maximum, so ${max} was used.`); v = max; }
    }
    if (rule.append) out[rule.to] = appendUnique(asList(out[rule.to]).slice(), asList(v));
    else if (hasOwn(out, rule.to)) { if (canon(out[rule.to]) !== canon(v)) warn(k, `${rule.to} was already set, so ${k} was not used.`); }
    else out[rule.to] = v;
  }
  for (const [k, v] of Object.entries(src)) if (!hasOwn(out, k)) out[k] = v;
  return out;
}

const TYPE_OK = {
  string: (v) => typeof v === 'string',
  integer: (v) => Number.isInteger(v),
  number: (v) => typeof v === 'number' && Number.isFinite(v),
  boolean: (v) => typeof v === 'boolean',
  array: (v) => Array.isArray(v),
  object: (v) => isObj(v),
};

function coerce(v, types) {
  if (types.includes('integer') && typeof v === 'string' && /^-?\d+$/.test(v.trim())) return Number(v.trim());
  if (types.includes('boolean') && (v === 'true' || v === 'false')) return v === 'true';
  if (types.includes('array') && (typeof v === 'string' || isObj(v))) return [v];
  if (types.includes('string') && typeof v === 'number') return String(v);
  return undefined;
}

/**
 * Make an input fit the target Actor's declared input schema (types, allowed values, minimum and maximum), so Apify
 * never refuses the run before it starts. Anything changed or left out is listed in warnings.
 */
export function conformInput(target, input, warn = () => {}) {
  const schema = PAIRS.schemas && PAIRS.schemas[target];
  if (!schema || !isObj(input)) return input;
  for (const k of Object.keys(input)) {
    const s = schema[k];
    if (!s) continue;
    let v = input[k];
    if (v === null) { delete input[k]; continue; }
    const types = asList(s.type);
    if (types.length && !types.some((t) => TYPE_OK[t] && TYPE_OK[t](v))) {
      const c = coerce(v, types);
      if (c === undefined) { warn(k, `${canon(v)} is not a valid ${types.join(' or ')} here and was left out.`); delete input[k]; continue; }
      v = c;
    }
    if (s.enum && !s.enum.some((e) => canon(e) === canon(v))) { warn(k, `${canon(v)} is not one of ${s.enum.map(canon).join(', ')} and was left out.`); delete input[k]; continue; }
    if (s.itemsEnum && Array.isArray(v)) {
      const kept = v.filter((x) => s.itemsEnum.some((e) => canon(e) === canon(x)));
      if (kept.length !== v.length) warn(k, `Values other than ${s.itemsEnum.map(canon).join(', ')} were left out.`);
      v = kept;
    }
    if (typeof v === 'number') {
      if (s.min !== undefined && v < s.min) { warn(k, `${v} is below the minimum of ${s.min} and was left out, so the default applies.`); delete input[k]; continue; }
      if (s.max !== undefined && v > s.max) { warn(k, `${v} is above the maximum of ${s.max}, so ${s.max} was used.`); v = s.max; }
    }
    input[k] = v;
  }
  return input;
}

/** Another Actor's input JSON as this Actor's input. Returns {input, warnings}. */
export function toOurInput(pairId, rivalInput, { target } = {}) {
  const pair = getPair(pairId);
  const warnings = [];
  const warn = (field, reason) => warnings.push({ field, reason });
  const [first, second] = rulesFor(pair, target, false);
  let input = runRules(first, clone(rivalInput || {}), {}, warn, false);
  if (second.length) input = runRules(second, input, {}, warn, false);
  return { input: conformInput(target || pair.ours, input, warn), warnings };
}

/** This Actor's input JSON as the other Actor's input (to compare both side by side). Returns {input, warnings}. */
export function toRivalInput(pairId, ourInput, { target } = {}) {
  const pair = getPair(pairId);
  const warnings = [];
  const warn = (field, reason) => warnings.push({ field, reason });
  const [first, second] = rulesFor(pair, target, true);
  let input = clone(ourInput || {});
  if (first.length) input = runRules(first, input, {}, warn, true);
  return { input: runRules(second, input, {}, warn, true), warnings };
}

// ------------------------------------------------------------------------------------------ output engine

function resolve(row, source) {
  if (source === '*') return row;
  if (typeof source === 'string') return getPath(row, source);
  let sawNull = false;
  for (const cand of source) {
    const [path, tf] = Array.isArray(cand) ? cand : [cand, undefined];
    let v = getPath(row, path);
    if (v === undefined) continue;
    if (tf) { const { t, o } = transformOf(tf); v = t.fwd(v, o, row); }
    if (v === null) { sawNull = true; continue; }
    return v;
  }
  return sawNull ? null : undefined;
}

function put(out, path, value, mode) {
  if (value === undefined) return;
  if (mode === 'merge' && hasPath(out, path)) return;
  setPath(out, path, clone(value));
}

const SPECIALS_OUT = {
  clockworksSource: {
    fwd(row, out, mode) {
      const kind = typeof row.sourceType === 'string' ? row.sourceType : '';
      const label = typeof row.sourceInput === 'string' ? row.sourceInput : '';
      const input = kind === 'profile' ? label.replace(/^@+/, '') : kind === 'hashtag' ? label.replace(/^#+/, '') : label;
      put(out, 'input', input, mode);
      if (kind === 'search') put(out, 'searchQuery', label, mode);
      if (kind === 'hashtag') put(out, 'searchHashtag', { name: input }, mode);
      if (kind === 'video') put(out, 'submittedVideoUrl', label, mode);
    },
    rev(row, out, mode) {
      if (typeof row.submittedVideoUrl === 'string') { put(out, 'sourceType', 'video', mode); put(out, 'sourceInput', row.submittedVideoUrl, mode); }
      else if (typeof row.searchQuery === 'string') { put(out, 'sourceType', 'search', mode); put(out, 'sourceInput', row.searchQuery, mode); }
      else if (isObj(row.searchHashtag) && typeof row.searchHashtag.name === 'string') { put(out, 'sourceType', 'hashtag', mode); put(out, 'sourceInput', row.searchHashtag.name, mode); }
      else if (typeof row.input === 'string' && row.input) put(out, 'sourceInput', row.input, mode);
    },
  },
  clockworksSlideshow: {
    fwd(row, out, mode) {
      if (row.isPhotoPost === true && Array.isArray(row.photos)) put(out, 'slideshowImageLinks', row.photos.map((p) => ({ tiktokLink: p, downloadLink: p })), mode);
    },
    rev(row, out, mode) {
      if (Array.isArray(row.slideshowImageLinks)) put(out, 'photos', row.slideshowImageLinks.map((l) => l?.downloadLink ?? l?.tiktokLink ?? null), mode);
    },
  },
  clockworksLocation: {
    fwd(row, out, mode) {
      if (row.poiId !== undefined && row.poiId !== null) put(out, 'locationMeta', { address: row.placeAddress ?? null, city: row.placeCity ?? null, locationName: row.placeName ?? null, locationId: row.poiId }, mode);
    },
    rev(row, out, mode) {
      const m = row.locationMeta;
      if (!isObj(m)) return;
      put(out, 'placeAddress', m.address ?? null, mode);
      put(out, 'placeCity', m.city ?? null, mode);
      put(out, 'placeName', m.locationName ?? null, mode);
      put(out, 'poiId', m.locationId ?? null, mode);
    },
  },
};

/**
 * One of our rows with the other Actor's column names.
 * mode "rival" (default): only the other Actor's columns, in its shapes. mode "merge": our row plus every column of
 * the other Actor we can fill; a column our row already has is never replaced.
 */
export function toRivalRow(pairId, row, { mode = 'rival' } = {}) {
  const pair = getPair(pairId);
  if (!isObj(row)) return row;
  const out = mode === 'merge' ? clone(row) : {};
  if (mode !== 'merge') for (const k of pair.output.keep || []) if (hasOwn(row, k)) out[k] = clone(row[k]);
  for (const [path, source, tf] of pair.output.map || []) {
    let v = resolve(row, source);
    if (v === undefined) continue;
    if (tf !== undefined) {
      const { t, o } = transformOf(tf);
      if (t.row && source !== '*') throw new Error(`Transform ${tf.fn || tf} needs "*" as its source`);
      v = t.fwd(v, o, row);
    }
    put(out, path, v, mode);
  }
  for (const name of pair.output.special || []) SPECIALS_OUT[name].fwd(row, out, mode);
  return out;
}

export function toRivalRows(pairId, rows, options) {
  return asList(rows).map((row) => toRivalRow(pairId, row, options));
}

function reverseEntries(pair) {
  const entries = [];
  const claimed = new Set();
  for (const [ours, theirs, tf] of pair.output.reverse || []) {
    entries.push({ ours, theirs, apply: tf === undefined ? (v) => v : (v) => { const { t, o } = transformOf(tf); return t.fwd(v, o); } });
    claimed.add(ours);
  }
  for (const [theirs, source, tf] of pair.output.map || []) {
    if (source === '*') continue;
    const first = typeof source === 'string' ? source : source.find((c) => typeof c === 'string');
    if (!first || claimed.has(first)) continue;
    let apply = (v) => v;
    if (tf !== undefined) {
      const { t, o } = transformOf(tf);
      if (!t.rev) continue;
      apply = (v) => t.rev(v, o);
    }
    entries.push({ ours: first, theirs, apply });
    claimed.add(first);
  }
  return entries;
}

/** A row of the other Actor with our column names (to merge old exports with new runs). Modes: "ours", "merge". */
export function toOurRow(pairId, rivalRow, { mode = 'ours' } = {}) {
  const pair = getPair(pairId);
  if (!isObj(rivalRow)) return rivalRow;
  const out = mode === 'merge' ? clone(rivalRow) : {};
  if (mode !== 'merge') for (const k of pair.output.keep || []) if (hasOwn(rivalRow, k)) out[k] = clone(rivalRow[k]);
  for (const { ours, theirs, apply } of reverseEntries(pair)) {
    const v = getPath(rivalRow, theirs);
    if (v === undefined) continue;
    put(out, ours, apply(v), mode);
  }
  for (const name of pair.output.special || []) SPECIALS_OUT[name].rev(rivalRow, out, mode);
  return out;
}

export function toOurRows(pairId, rows, options) {
  return asList(rows).map((row) => toOurRow(pairId, row, options));
}

// ------------------------------------------------------------------------------- Google results as pages

const GOOGLE = 'apify-google-search-scraper';

function serpResult(row) {
  const r = toRivalRow(GOOGLE, row);
  delete r.searchQuery;
  return { ...r, productInfo: {} };
}

/**
 * Our one-row-per-result Google rows grouped the way apify/google-search-scraper stores them: one object per
 * results page with organicResults, paidResults, peopleAlsoAsk, relatedQueries and searchQuery.
 */
export function toRivalPages(rows) {
  const pages = new Map();
  for (const row of asList(rows)) {
    if (!isObj(row)) continue;
    const key = canon([row.searchQuery ?? null, row.page ?? 1, row.countryCode ?? null, row.languageCode ?? null]);
    if (!pages.has(key)) {
      const paa = Array.isArray(row.peopleAlsoAskDetails)
        ? row.peopleAlsoAskDetails.map((q) => ({ question: q?.question ?? null, answer: q?.snippet ?? null, url: q?.url ?? null, title: q?.title ?? null, date: q?.date ?? null }))
        : asList(row.peopleAlsoAsk).map((q) => ({ question: q, answer: null, url: null, title: null, date: null }));
      const related = asList(row.relatedQueries).length ? asList(row.relatedQueries) : asList(row.relatedSearches);
      pages.set(key, {
        searchQuery: T.serpQuery.fwd(row),
        resultsTotal: null,
        relatedQueries: related.map((q) => (isObj(q) ? { title: q.title ?? q.query ?? null, url: q.url ?? null } : { title: q, url: null })),
        paidResults: [],
        paidProducts: [],
        organicResults: [],
        peopleAlsoAsk: paa,
        aiOverview: row.aiOverview ?? null,
      });
    }
    const page = pages.get(key);
    const result = serpResult(row);
    if (row.isPaid === true || row.type === 'paid' || row.type === 'ad') page.paidResults.push({ ...result, type: 'paid' });
    else if (row.type === undefined || row.type === 'organic') page.organicResults.push(result);
  }
  return [...pages.values()];
}

/** apify/google-search-scraper page objects back into our one-row-per-result shape. */
export function fromRivalPages(pages) {
  const rows = [];
  for (const page of asList(pages)) {
    if (!isObj(page)) continue;
    const q = isObj(page.searchQuery) ? page.searchQuery : {};
    const base = {
      searchQuery: q.term ?? null,
      countryCode: typeof q.countryCode === 'string' ? q.countryCode.toLowerCase() : null,
      languageCode: q.languageCode ?? null,
      page: q.page ?? 1,
      searchUrl: q.url ?? null,
    };
    const both = [...asList(page.organicResults).map((r) => [r, false]), ...asList(page.paidResults).map((r) => [r, true])];
    for (const [r, paid] of both) {
      if (!isObj(r)) continue;
      rows.push({
        ...base,
        position: r.position ?? null,
        type: paid ? 'paid' : 'organic',
        isPaid: paid,
        title: r.title ?? null,
        url: r.url ?? null,
        displayedUrl: r.displayedUrl ?? null,
        description: r.description ?? null,
        emphasizedKeywords: r.emphasizedKeywords ?? null,
        sitelinks: r.siteLinks ?? [],
        date: r.date ?? null,
      });
    }
  }
  return rows;
}

// ------------------------------------------------------------------------- lookup by the Actor you used before

const ID_RE = /^[A-Za-z0-9]{17}$/;

/** "owner/name", "owner~name", an apify.com or console URL, or an Actor ID, as one lookup key. */
function actorKey(ref) {
  if (typeof ref !== 'string') return '';
  let key = ref.trim().replace(/^https?:\/\/(www\.|console\.)?apify\.com\//i, '').replace(/^(actors|acts)\//i, '');
  key = key.replace(/[?#].*$/, '').replace(/\/+$/, '');
  if (ID_RE.test(key)) return key;
  key = key.replace('~', '/');
  return key.toLowerCase();
}

/** The pair id for the Actor you used before (or a pair id itself). Throws on an unknown Actor. */
export function pairFor(actorRef) {
  if (PAIRS.pairs && hasOwn(PAIRS.pairs, actorRef)) return actorRef;
  const key = actorKey(actorRef);
  for (const [id, pair] of Object.entries(PAIRS.pairs || {})) {
    if (pair.rival.toLowerCase() === key || pair.rivalId === key) return id;
  }
  throw new Error(`No Preternix drop-in is listed for "${actorRef}". Known Actors: ${Object.values(PAIRS.pairs || {}).map((p) => p.rival).join(', ')}`);
}

/** Every supported switch: the Actor you used, its ID, the Preternix Actor and its immutable Actor ID. */
export const TARGETS = Object.freeze(Object.fromEntries(Object.values(PAIRS.pairs || {}).map((p) => [
  p.rival, Object.freeze({ rivalId: p.rivalId, target: p.ours, targetId: p.oursId }),
])));

/** Your saved input for the old Actor, rewritten for its Preternix drop-in. Returns {actorId, target, input, warnings}. */
export function toPreternixInput(actorRef, rivalInput) {
  const id = pairFor(actorRef);
  const pair = PAIRS.pairs[id];
  const { input, warnings } = toOurInput(id, rivalInput);
  return { actorId: pair.oursId, target: pair.ours, input, warnings };
}

/** Preternix rows with the old Actor's column names. mode "rival" (default) or "merge". */
export function normalizeRows(actorRef, rows, options) {
  return toRivalRows(pairFor(actorRef), rows, options);
}

export function normalizeRow(actorRef, row, options) {
  return toRivalRow(pairFor(actorRef), row, options);
}
