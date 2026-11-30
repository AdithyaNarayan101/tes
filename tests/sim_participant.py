"""Headless simulated participant for tasks/set-game.html (Playwright).
Responds via real key presses / clicks / touch taps; RT and errors grow with trial level.
usage: python sim.py <outdir> <mode> <device> <query> [--pause] [--end-after N]
device: desktop | phone | phone-land
"""
import sys, time, json, random, pathlib, argparse
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('mode'); ap.add_argument('device'); ap.add_argument('query')
ap.add_argument('--pause', action='store_true'); ap.add_argument('--end-after', type=int, default=0)
ap.add_argument('--shots', action='store_true'); ap.add_argument('--pause-mid', action='store_true'); ap.add_argument('--game', default='', help='start from the game menu by clicking this tile (verify|search|reveal|draw); query is ignored')
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
html = pathlib.Path(__file__).resolve().parent.parent / 'tasks/set-game.html'
random.seed(1)
shots_done = set()

def shot(page, name):
    if a.shots and name not in shots_done:
        shots_done.add(name); page.screenshot(path=str(out / f'{a.device}_{a.mode}_{name}.png'))

with sync_playwright() as p:
    import os
    chrome = os.environ.get('CHROME_PATH')  # optional: use a system Chrome instead of Playwright's Chromium
    b = p.chromium.launch(executable_path=chrome, args=['--no-sandbox']) if chrome else p.chromium.launch()
    if a.device == 'desktop':
        ctx = b.new_context(viewport={'width': 1280, 'height': 800}, accept_downloads=True)
    else:
        dev = dict(p.devices['iPhone 13' if a.device == 'phone' else 'iPhone 13 landscape'])
        dev.pop('default_browser_type', None)
        ctx = b.new_context(**dev, accept_downloads=True)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    page.on('dialog', lambda d: (errors.append('dialog: ' + d.message), d.dismiss()))
    dls = []
    def on_dl(d):
        path = out / d.suggested_filename; d.save_as(str(path)); dls.append(d.suggested_filename)
    page.on('download', on_dl)
    touch = a.device != 'desktop'
    if a.game:
        page.goto(html.as_uri())
        shot(page, '00_menu')
        (page.tap if touch else page.click)(f'.tile[data-game="{a.game}"]')
    else:
        page.goto(html.as_uri() + '?' + a.query)
        shot(page, '01_setup')
        (page.tap if touch else page.click)('#startBtn')
    last_onset = None; n = 0; paused_once = hidden_once = False
    t0 = time.time()
    while True:
        st = page.evaluate('SETTASK.state')
        if st == 'done': break
        if time.time() - t0 > 1500: errors.append('TIMEOUT'); break
        for bid, nm in (('#goBtn', '02_instructions'), ('#contBtn', '05_break')):
            if page.locator(bid).count() and page.locator(bid).is_visible() and not page.locator('#overlay.on').count():
                shot(page, nm)
                time.sleep(0.15)
                (page.tap if touch else page.click)(bid)
                time.sleep(0.1)
        cur = page.evaluate('SETTASK.current')
        if not cur or cur['onset'] == last_onset:
            time.sleep(0.03); continue
        last_onset = cur['onset']; n += 1
        lvl = cur['level']
        if a.end_after and n >= a.end_after:
            (page.tap if touch else page.click)('#endBtn'); time.sleep(0.3)
            shot(page, '07_enddialog')
            (page.tap if touch else page.click)('#confirmEnd'); time.sleep(1.0)
            continue
        # pause / restart tests on trials 8 and 12
        if a.pause and n == 8 and not paused_once:
            paused_once = True; time.sleep(0.2)
            if touch: page.tap('#pauseBtn')
            else: page.keyboard.press('p')
            time.sleep(0.4); shot(page, '06_paused')
            if touch: page.tap('#resumeBtn')
            else: page.keyboard.press('p')
            continue
        if a.pause and n == 12 and not hidden_once:
            hidden_once = True; time.sleep(0.2)
            page.evaluate("Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'));")
            time.sleep(0.3)
            page.evaluate("Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'})")
            (page.tap if touch else page.click)('#resumeBtn')
            continue
        if cur['mode'] == 'verify':
            shot(page, '03_trial')
            rt = 0.35 + 0.12 * lvl + (0.05 if cur['type'] == 'nonset' else 0) + random.gauss(0, 0.05)
            err = random.random() < 0.03 + 0.04 * lvl
            ans = cur['isSet'] != err
            time.sleep(max(0.15, rt))
            if touch: page.tap('.big.yes' if ans else '.big.no')
            elif random.random() < 0.8: page.keyboard.press('j' if ans else 'f')
            else: page.click('.big.yes' if ans else '.big.no')
        elif cur['mode'] == 'reveal':
            shot(page, '03_reveal_start')
            k = cur['n'] if random.random() < 0.7 else random.randint(0, cur['n'] - 1)
            for j in range(k):
                time.sleep(0.25 + 0.05 * lvl + random.uniform(0, 0.1))
                if touch: page.tap('.big.draw')
                elif random.random() < 0.6: page.keyboard.press(' ')
                else: page.click('.big.draw')
                if j == 1: shot(page, '04_reveal_partial')
            time.sleep(0.3)
            p_ok = 0.95 if k == cur['n'] else 0.6
            ans = cur['isSet'] if random.random() < p_ok else not cur['isSet']
            if touch: page.tap('.big.yes' if ans else '.big.no')
            else: page.keyboard.press('j' if ans else 'f')
        elif cur['mode'] == 'draw':
            # draw until a set is on the table; notice it with a probability, else keep drawing
            n_max = cur['n']; noticed = False
            def pick(i):
                if touch: page.tap(f'.card[data-i="{i}"]')
                elif random.random() < 0.6: page.keyboard.press('1234567890qwertyuioasdfghjklzxcvbnm'[i])
                else: page.click(f'.card[data-i="{i}"]')
                time.sleep(0.07)
            while True:
                drawn = page.evaluate('SETTASK.current.drawn()')
                sets = page.evaluate('SETTASK.current.sets()')
                if sets and random.random() < 0.6:
                    if random.random() < 0.15:  # a wrong claim first
                        cand = [i for i in range(drawn) if i not in sets[0]][:len(sets[0])]
                        if len(cand) == len(sets[0]):
                            for i in cand: pick(i)
                            time.sleep(0.6)
                    shot(page, '04_draw_found')
                    for i in sets[0]: pick(i)
                    break
                if drawn >= n_max:
                    (page.tap if touch else page.click)('.big.no'); break
                time.sleep(0.15 + 0.02 * drawn * drawn / 4 + random.uniform(0, 0.1))
                if touch: page.tap('.big.draw')
                else: page.keyboard.press(' ')
                if drawn == 6: shot(page, '03_draw_table')
                time.sleep(0.05)
        else:
            shot(page, '03_board')
            ncard = cur['n']; tgt = cur['target']
            def pick(i):
                if touch: page.tap(f'.card[data-i="{i}"]')
                elif random.random() < 0.6: page.keyboard.press('1234567890qwertyuioasdfghjklzxcvbnm'[i])
                else: page.click(f'.card[data-i="{i}"]')
                time.sleep(0.08)
            time.sleep(0.3 + 0.35 * lvl + random.uniform(0, 0.3))
            if a.pause_mid and n == 5:
                wrong = [i for i in range(ncard) if i not in tgt][:len(tgt)]
                for i in wrong: pick(i)
                time.sleep(0.6); pick(tgt[0]); page.keyboard.press('p'); time.sleep(0.4); page.keyboard.press('p')
                continue
            if random.random() < 0.15 * lvl:
                wrong = random.sample([i for i in range(ncard) if i not in tgt], len(tgt))
                for i in wrong[:-1]: pick(i)
                shot(page, '04_selecting')
                pick(wrong[-1]); time.sleep(0.6)
            for i in tgt: pick(i)
        time.sleep(0.05)
    for _ in range(100):  # let the end-of-session downloads land before reporting
        page.wait_for_timeout(100)
        if any(x.endswith('_ALL.csv') for x in dls): break
    time.sleep(1.0)
    page.evaluate('window.scrollTo(0,0)')
    shot(page, '08_summary')
    if a.shots:
        page.evaluate("document.querySelector('#app').style.height='auto';document.querySelector('#stage').style.overflow='visible'")
        page.screenshot(path=str(out / f'{a.device}_{a.mode}_08_summary_full.png'), full_page=True)
    # summary panel scroll capture for phone
    json.dump({'downloads': dls, 'errors': errors, 'n_onsets': n, 'secs': round(time.time() - t0)}, open(out / 'run.json', 'w'), indent=1)
    print(json.dumps({'downloads': dls, 'errors': errors, 'n': n, 'secs': round(time.time() - t0)}))
    b.close()
