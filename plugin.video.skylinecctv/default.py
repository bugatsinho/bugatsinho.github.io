# -*- coding: utf-8 -*-
import re
import sys
import six
import requests
from kodi_six import xbmcaddon, xbmcgui, xbmcplugin, xbmc
from six.moves.urllib.parse import urljoin, unquote_plus, quote_plus, quote, unquote
from six.moves import zip
from resources.modules import control, client

ADDON = xbmcaddon.Addon()
ADDON_DATA = ADDON.getAddonInfo('profile')
ADDON_PATH = ADDON.getAddonInfo('path')
DESCRIPTION = ADDON.getAddonInfo('description')
FANART = ADDON.getAddonInfo('fanart')
ICON = ADDON.getAddonInfo('icon')
ID = ADDON.getAddonInfo('id')
NAME = ADDON.getAddonInfo('name')
VERSION = ADDON.getAddonInfo('version')
Lang = ADDON.getLocalizedString
Dialog = xbmcgui.Dialog()
vers = VERSION
ART = ADDON_PATH + "/resources/icons/"

BASEURL = 'https://www.skylinewebcams.com/{0}/webcam.html'
base_url = 'https://www.skylinewebcams.com'
new_url = 'https://www.skylinewebcams.com/{0}/new-livecams.html'

headers = {'User-Agent': 'iPad',
		   'Referer': BASEURL}


# reload(sys)
# sys.setdefaultencoding("utf-8")

def get_lang():
	lang = ADDON.getSetting('lang').encode('utf-8') if six.PY2 else ADDON.getSetting('lang')
	lang_dict = {'English': 'en',
				 'Ελληνικά': 'el',
				 'Greek': 'el',
				 'Español': 'es',
				 'Français': 'fr',
				 'Deutsch': 'de',
				 'Italiano': 'it',
				 'Polish': 'pl',
				 'Hrvatski': 'hr',
				 'Slovenski': 'sl'}

	return lang_dict.get(lang, 'en')


web_lang = get_lang()


def Main_menu():
	addDir('[B][COLOR white]Top Live Cams[/COLOR][/B]',
		   'https://www.skylinewebcams.com/{0}/top-live-cams.html'.format(web_lang), 5, ICON, FANART, '')
	addDir('[B][COLOR white]New Live Cams[/COLOR][/B]', new_url.format(web_lang), 5, ICON, FANART, '')
	addDir('[B][COLOR white]Live Cams by Country[/COLOR][/B]', BASEURL.format(web_lang), 4, ICON, FANART, '')
	addDir('[B][COLOR white]Live Cams by Category[/COLOR][/B]', BASEURL.format(web_lang), 9, ICON, FANART, '')
	addDir('[B][COLOR white]Random Live Cam[/COLOR][/B]', base_url, 3, ICON, FANART, '')
	addDir('[B][COLOR white]Greek Live Cams[/COLOR][/B]', BASEURL.format(web_lang), 8, ICON, FANART, '')
	hw = hw_settings()
	if hw:
		addDir('[B][COLOR cyan]Hardware Decoding: {0}[/COLOR][/B]'.format('[COLOR lime]ON[/COLOR]' if any(on for _, on in hw) else '[COLOR red]OFF[/COLOR]'),
			   '', 10, ICON, FANART, 'Cams switch it off automatically while playing. Black screen elsewhere? Turn it OFF here.')
	addDir('[B][COLOR cyan]Settings[/COLOR][/B]', '', 7, ICON, FANART, '')
	addDir('[B][COLOR gold]Version: [COLOR lime]%s[/COLOR][/B]' % vers, '', 'BUG', ICON, FANART, '')
	xbmcplugin.setContent(int(sys.argv[1]), 'movies')


def _home_url():
	return '{0}/{1}.html'.format(base_url, web_lang)


def _parse_cams(html):
	# Site markup (2026 redesign): <div class="cam"><span class="thumb"><img src alt>...</span>
	# <div class="cam-body"><a class="cam-title" href>Name</a><div class="meta">...</div></div></div>
	cams = []
	for block in html.split('<div class="cam">')[1:]:
		m = re.search(r'class="cam-title" href="([^"]+)">(.*?)</a>', block, re.DOTALL)
		if not m:
			continue
		link = client.replaceHTMLCodes(m.group(1))
		link = base_url + link if link.startswith('/') else link
		name = six.ensure_str(client.replaceHTMLCodes(clear_Title(m.group(2))))
		img = re.search(r'<img src="([^"]+)"', block)
		poster = 'https:' + img.group(1) if img and img.group(1).startswith('//') else (img.group(1) if img else ICON)
		meta = re.search(r'<div class="meta[^"]*">(.*?)</div>', block, re.DOTALL)
		desc = ' - '.join(re.findall(r'>([^<]+)<', '>' + meta.group(1) + '<')) if meta else ''
		desc = six.ensure_str(client.replaceHTMLCodes(desc))
		cams.append((link, name, poster, desc))
	return cams


def get_cat_cams():
	html = six.ensure_str(getContent(_home_url()))
	cats = re.findall(r'<a class="cam cam-link" href="([^"]*live-cams-category[^"]+)">.*?<img src="([^"]+)".*?'
					   r'class="cam-title">([^<]+)<', html, re.DOTALL)
	for link, icon, name in cats:
		name = six.ensure_str(client.replaceHTMLCodes(name))
		name = '[B][COLOR white]{}[/COLOR][/B]'.format(name)
		addDir(name, base_url + link, 5, icon, FANART, '')
	xbmcplugin.setContent(int(sys.argv[1]), 'movies')

	# addDir('[B][COLOR white]Beaches[/COLOR][/B]',
	#        'https://www.skylinewebcams.com/{0}/live-cams-category/beach-cams.html'.format(web_lang), 5, ICON, FANART, '')
	# addDir('[B][COLOR white]CITY Views[/COLOR][/B]',
	#        'https://www.skylinewebcams.com/{0}/live-cams-category/city-cams.html'.format(web_lang), 5, ICON, FANART, '')
	# addDir('[B][COLOR white]Landscapes[/COLOR][/B]',
	#        'https://www.skylinewebcams.com/{0}/live-cams-category/nature-mountain-cams.html'.format(web_lang), 5, ICON,
	#        FANART, '')
	# addDir('[B][COLOR white]Landscapes[/COLOR][/B]',
	#        'https://www.skylinewebcams.com/{0}/live-cams-category/nature-mountain-cams.html'.format(web_lang), 5, ICON, FANART, '')


def get_greek_cams():
	link = 'https://www.livecameras.gr/'
	r = six.ensure_str(client.request(link, headers={"User-Agent": client.agent()}))
	# JS playlist: const cameras = [ ["title", "/thumbs/x.jpg", "//livecameras.gr:30443/live/x/playlist.m3u8"], ... ]
	cams = re.findall(r'\[\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+\.m3u8)"\s*\]', r)
	# Offline cams answer 404; the site's own status feed lists the online keys ({"kopa1": true, ...})
	try:
		import json
		online = json.loads(client.request('https://livecameras.gr/stream_status.php', headers={"User-Agent": client.agent()}))
		cams = [c for c in cams if online.get(c[2].split('/live/')[-1].split('/')[0]) is True] or cams
	except Exception:
		pass
	for name, poster, stream in cams:
		name = six.ensure_str(client.replaceHTMLCodes(name))
		stream = 'https:' + stream if stream.startswith('//') else stream  # plain http answers 400
		poster = link.rstrip('/') + poster if poster.startswith('/') else poster
		addDir('[B][COLOR white]%s[/COLOR][/B]' % name, stream, 100, poster, '', name)


def get_the_random(url):  # 3
	get_content(_home_url())


def get_country(url):  # 4
	r = six.ensure_str(getContent(url))
	r = r.split('class="continents"', 1)[-1].split('</section>', 1)[0]
	r = [(n, l) for l, n in re.findall(r'<a href="([^"]+)">([^<]+)</a>', r)]
	for name, link in r:
		name = re.sub('<.+?>', '', name).replace('&nbsp;', ' ')
		name = client.replaceHTMLCodes(name)
		name = '[B][COLOR white]{}[/COLOR][/B]'.format(name)
		link = client.replaceHTMLCodes(link)
		if six.PY2:
			name = name.encode('utf-8')
			link = link.encode('utf-8')
		link = base_url + link if link.startswith('/') else link
		addDir(name, link, 5, ICON, FANART, '')
	xbmcplugin.setContent(int(sys.argv[1]), 'movies')


def get_new(url):
	r = six.ensure_str(getContent(url))
	r = client.parseDOM(r, 'div', attrs={'class': 'row'})[0]
	r = zip(client.parseDOM(r, 'a', ret='href'),
			client.parseDOM(r, 'img', ret='src'),
			client.parseDOM(r, 'img', ret='alt'))
	for link, poster, name in r:
		name = client.replaceHTMLCodes(name)

		link = client.replaceHTMLCodes(link)
		link = 'https:' + link if link.startswith('//') else link

		poster = client.replaceHTMLCodes(poster)
		poster = 'https:' + poster if poster.startswith('//') else poster
		if six.PY2:
			poster = poster.encode('utf-8')
			name = name.encode('utf-8')
			link = link.encode('utf-8')

		addDir('[B][COLOR white]%s[/COLOR][/B]' % name, link, 100, poster, FANART, '')
	xbmcplugin.setContent(int(sys.argv[1]), 'movies')


def get_content(url):  # 5
	r = six.ensure_str(getContent(url))
	for link, name, poster, desc in _parse_cams(r):
		addDir('[B][COLOR white]%s[/COLOR][/B]' % name, link, 100, poster, '', desc)
	xbmcplugin.setContent(int(sys.argv[1]), 'movies')


def clear_Title(txt):
	txt = re.sub('<.+?>', '', txt)
	txt = txt.replace("&quot;", "\"").replace('()', '').replace("&#038;", "&").replace('&#8211;', ':')
	txt = txt.replace("&amp;", "&").replace('&#8217;', "'").replace('&#039;', ':').replace('&#;', '\'')
	txt = txt.replace("&#38;", "&").replace('&#8221;', '"').replace('&#8216;', '"').replace('&#160;', '')
	txt = txt.replace("&nbsp;", "").replace('&#8220;', '"').replace('\t', ' ').replace('\n', ' ')
	return txt


def Open_settings():
	control.openSettings()


# Kodi's hardware-decode switches per platform. Android is checked before Linux (it matches both).
HW_SETTINGS = [('System.Platform.Darwin', ['videoplayer.usevtb']),
			   ('System.Platform.Android', ['videoplayer.usemediacodecsurface', 'videoplayer.usemediacodec']),
			   ('System.Platform.Windows', ['videoplayer.usedxva2']),
			   ('System.Platform.Linux', ['videoplayer.useprimedecoder', 'videoplayer.usevaapi'])]


def _jsonrpc(method, **params):
	import json
	r = control.jsonrpc(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}))
	return json.loads(r).get('result')


def hw_settings():
	# [(setting id, enabled)] for this platform's switches. guisettings carries other platforms'
	# switches too (e.g. usemediacodec on macOS), so pick by platform, not by existence.
	for cond, ids in HW_SETTINGS:
		if xbmc.getCondVisibility(cond):
			found = []
			for sid in ids:
				res = _jsonrpc('Settings.GetSettingValue', setting=sid)
				if res and 'value' in res:
					found.append((sid, res['value']))
			return found
	return []


def set_hw(sids, value):
	for sid in sids:
		_jsonrpc('Settings.SetSettingValue', setting=sid, value=value)


def toggle_hw():  # 10
	hw = hw_settings()
	if not hw:
		control.infoDialog('Hardware decoding setting not found on this device', NAME)
		return
	on = any(v for _, v in hw)
	set_hw([sid for sid, _ in hw], not on)
	control.infoDialog('Hardware decoding: {0}'.format('OFF' if on else 'ON'), NAME)
	xbmc.executebuiltin('Container.Refresh')


def getRandom():
	import random
	WEBBROWSER = [['%s.0' % i for i in range(18, 50)], ['37.0.2062.103', '37.0.2062.120', '37.0.2062.124', '38.0.2125.101','38.0.2125.104',
		'38.0.2125.111', '39.0.2171.71', '39.0.2171.95', '39.0.2171.99', '40.0.2214.93', '40.0.2214.111', '40.0.2214.115', '39.0.2171.99',
		'40.0.2214.93', '40.0.2214.111', '40.0.2214.115', '42.0.2311.90', '42.0.2311.135', '42.0.2311.152', '43.0.2357.81', '43.0.2357.124',
		'44.0.2403.155', '44.0.2403.157', '45.0.2454.101', '45.0.2454.85', '46.0.2490.71', '46.0.2490.80', '46.0.2490.86', '47.0.2526.73',
		'47.0.2526.80', '49.0.2623.112', '50.0.2661.86'], ['11.0'], ['8.0', '9.0', '10.0', '10.6']]
	WINDOWS = ['Windows NT 10.0', 'Windows NT 7.0', 'Windows NT 6.3', 'Windows NT 6.2', 'Windows NT 6.1', 'Windows NT 6.0',
		'Windows NT 5.1', 'Windows NT 5.0']
	FEATURES = ['; WOW64', '; Win64; IA64', '; Win64; x64', '']
	RANDOM_AGENT = ['Mozilla/5.0 ({windows}{features}; rv:{browser}) Gecko/20100101 Firefox/{browser}',
		'Mozilla/5.0 ({windows}{features}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{browser} Safari/537.36',
		'Mozilla/5.0 ({windows}{features}; Trident/7.0; rv:{browser}) like Gecko']
	index = random.randrange(len(RANDOM_AGENT))
	releases = {'windows': random.choice(WINDOWS), 'features': random.choice(FEATURES), 'browser': random.choice(WEBBROWSER[index])}
	new_agent = RANDOM_AGENT[index].format(**releases)
	return new_agent

def _header(ORIGIN=None, REFERRER=None):
	header = {} # !!! Accept-Language only set if browser should offer these languages !!!
	header['Cache-Control'] = 'public, max-age=300'
	header['Accept'] = 'application/json, application/x-www-form-urlencoded, text/plain, */*'
	header['documentLifecycle'] = 'active'
	header['User-Agent'] = getRandom()
	header['DNT'] = '1'
	header['Upgrade-Insecure-Requests'] = '1'
	header['Accept-Encoding'] = 'gzip'
	if ORIGIN: header['Origin'] = ORIGIN
	if REFERRER: header['Referer'] = REFERRER
	return header

def getContent(url, method='GET', queries='TEXT', ORG=base_url, REF=BASEURL, headers={}, redirects=True, verify=True, data=None, json=None, timeout=30):
	ANSWER = None
	try:
		response = requests.request(method, url, headers=_header(ORG, REF), allow_redirects=redirects, verify=verify, timeout=timeout)
		ANSWER = response.json() if queries == 'JSON' else response.text if queries == 'TEXT' else response
	except requests.exceptions.RequestException as exc:
		return sys.exit(0)
	return ANSWER

def resolve(name, url, iconimage, description):
	# xbmc.log('URLLLL: {}'.format(url))
	if 'm3u8' in url:
		link = url
		# Referer = the stream's own origin (livecameras.gr 403s a skylinewebcams Referer)
		origin = re.match(r'(https?://[^/]+/)', url)
		link += '|User-Agent={}&Referer={}'.format('iPad', quote_plus(origin.group(1) if origin else url))
		title = Plot = name
		liz = xbmcgui.ListItem(name)
		liz.setArt({'icon': iconimage, 'thumb': iconimage})
	else:
		url = base_url + url if url.startswith('/') else url
		info = getContent(url)
		info = six.ensure_str(info, encoding='utf-8')

		def _rx(pattern):
			m = re.search(pattern, info, re.DOTALL)
			return m.group(1) if m else ''

		head = client.parseDOM(info, 'title')[0]
		onviewers = _rx(r'id="v_now">([^<]+)<')
		local_time = _rx(r'id="servertime"[^>]*datetime="([^"]+)"')
		title = client.parseDOM(info, 'h1')[0]
		title = '{0} - Local Time: [COLOR gold]{1}[/COLOR]'.format(title, local_time)
		descr = _rx(r'<meta name="description" content="([^"]*)"')
		Plot = ('Title: {0}\n'
				'Online Viewers: [COLOR lime]{1}[/COLOR]\n'
				'Local Time: [COLOR gold]{2}[/COLOR]\n'
				'Description: {3}').format(head, onviewers, local_time, clear_Title(descr))

		poster = client.parseDOM(info, 'meta', ret='content', attrs={'property': 'og:image'})[0]
		if 'videoId:' in info:
			youtube_id = re.findall('''videoId\\s*:\\s*['"]([a-zA-Z0-9_-]+)['"]''', info, re.DOTALL )[0]
			link = 'plugin://plugin.video.youtube/play/?video_id={}'.format(youtube_id)
		else:
			link = re.findall(r'''source:\s*['"](.+?)['"]\s*,''', info, re.DOTALL)[0]
			link = "https://hd-auth.skylinewebcams.com/" + link.replace('livee', 'live') if link.startswith(
				'live') else link
			# xbmc.log('LINK: {}'.format(link))
			link += '|User-Agent=iPad&Referer={}'.format(BASEURL)
		if six.PY2:
			head = head.encode('utf-8')
			link = str(link)
		liz = xbmcgui.ListItem(head)
		liz.setArt({'icon': iconimage, 'thumb': iconimage, 'poster': poster, 'fanart': fanart})

	try:
		set_info(liz, title, Plot)
		liz.setProperty("IsPlayable", "true")
		liz.setPath(link)
		# The cams send full-range (yuvj420p) H.264, which hardware decoders can render black
		# (confirmed on macOS VideoToolbox); software decoding shows it fine. Switch hardware
		# decoding off for this playback only, then put back what was on.
		hw_was_on = [sid for sid, on in hw_settings() if on] if '.m3u8' in link else []
		set_hw(hw_was_on, False)
		xbmcplugin.setResolvedUrl(int(sys.argv[1]), True, liz)
		if hw_was_on:
			restore_hw_after_playback(hw_was_on)
	except:
		control.infoDialog("[COLOR red]Dead Link[/COLOR]!\n[COLOR white]Please Try Another[/COLOR]", NAME, '')


def restore_hw_after_playback(sids):
	# ponytail: this plugin call stays alive until playback ends; if Kodi is killed meanwhile,
	# hardware decoding stays off until toggled back from the addon menu.
	player, monitor = xbmc.Player(), xbmc.Monitor()
	for _ in range(60):  # up to 30 s for playback to start
		if player.isPlaying() or monitor.waitForAbort(0.5):
			break
	while player.isPlaying() and not monitor.waitForAbort(1):
		pass
	set_hw(sids, True)


def set_info(liz, title, plot):
	# Kodi 20+ InfoTagVideo setters; Kodi 18/19 lack setTitle -> setInfo() (deprecated from 20)
	try:
		tag = liz.getVideoInfoTag()
		tag.setTitle(title)
		tag.setPlot(plot)
	except AttributeError:
		liz.setInfo(type="Video", infoLabels={"Title": title, "Plot": plot})


def addDir(name, url, mode, iconimage, fanart, description):
	u = sys.argv[0] + "?url=" + quote_plus(url) + "&mode=" + str(mode) + "&name=" + quote_plus(
		name) + "&iconimage=" + quote_plus(iconimage) + "&description=" + quote_plus(description)
	ok = True
	liz = xbmcgui.ListItem(name)
	liz.setArt({'icon': iconimage, 'thumb': iconimage, 'poster': iconimage, 'fanart': fanart})
	set_info(liz, name, description)
	liz.setProperty('fanart_image', fanart)
	if mode == 100 or mode == 'BUG' or mode == 7:
		liz.setProperty("IsPlayable", "true")
		ok = xbmcplugin.addDirectoryItem(handle=int(sys.argv[1]), url=u, listitem=liz, isFolder=False)
	elif mode == 10:
		ok = xbmcplugin.addDirectoryItem(handle=int(sys.argv[1]), url=u, listitem=liz, isFolder=False)
	else:
		ok = xbmcplugin.addDirectoryItem(handle=int(sys.argv[1]), url=u, listitem=liz, isFolder=True)
	return ok


def get_params():
	param = []
	paramstring = sys.argv[2]
	if len(paramstring) >= 2:
		params = sys.argv[2]
		cleanedparams = params.replace('?', '')
		if (params[len(params) - 1] == '/'): params = params[0:len(params) - 2]
		pairsofparams = cleanedparams.split('&')
		param = {}
		for i in range(len(pairsofparams)):
			splitparams = {}
			splitparams = pairsofparams[i].split('=')
			if (len(splitparams)) == 2: param[splitparams[0]] = splitparams[1]
	return param


params = get_params()
url = BASEURL
name = NAME
iconimage = ICON
mode = None
fanart = FANART
description = DESCRIPTION
query = None

try:
	url = unquote_plus(params["url"])
except:
	pass
try:
	name = unquote_plus(params["name"])
except:
	pass
try:
	iconimage = unquote_plus(params["iconimage"])
except:
	pass
try:
	mode = int(params["mode"])
except:
	pass
try:
	fanart = unquote_plus(params["fanart"])
except:
	pass
try:
	description = unquote_plus(params["description"])
except:
	pass
try:
	query = unquote_plus(params["query"])
except:
	pass

print(str(NAME) + ': ' + str(VERSION))
print("Mode: " + str(mode))
print("URL: " + str(url))
print("Name: " + str(name))
print("IconImage: " + str(iconimage))
#########################################################

if mode is None:
	Main_menu()
elif mode == 3:
	get_the_random(url)
elif mode == 4:
	get_country(url)
elif mode == 5:
	get_content(url)
elif mode == 6:
	get_new(url)
elif mode == 7:
	Open_settings()
elif mode == 8:
	get_greek_cams()
elif mode == 9:
	get_cat_cams()
elif mode == 10:
	toggle_hw()
elif mode == 100:
	resolve(name, url, iconimage, description)
xbmcplugin.endOfDirectory(int(sys.argv[1]))
