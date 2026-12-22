"""Probe trusted Auteur checkouts with Playwright Chromium and a simulated clipboard."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

PROBE = r"""
async delayed => {
  const el = id => document.getElementById(id);
  const tick = () => new Promise(resolve => setTimeout(resolve, 0));
  const path = 'Book A/ação & <test> "x".json';
  let value, deny = false, reject;
  const results = {};
  Object.defineProperty(navigator, 'clipboard', {value: {
    writeText: text => {
      if (deny) return new Promise((_, fail) => { reject = fail; });
      value = text;
      return Promise.resolve();
    }
  }});
  probe.state.sceneRealization = {scenes: [{scene_id: 'a'}]};
  probe.state.sceneRealizationRequest = {
    scene_id: 'a', request_path: path, agent_message: 'whole'
  };
  probe.renderSelectedSceneRealization();
  el('scene-realization-copy-message').click();
  await tick();
  results.sceneMessage = value === 'whole';
  el('scene-realization-copy-path')?.click();
  await tick();
  results.scenePath = value === path;
  probe.state.sceneRealizationRequest = null;
  probe.renderSelectedSceneRealization();
  results.withdrawn = el('scene-realization-agent-handoff').hidden;
  const box = el('post-draft-evidence');
  for (let e = box; e; e = e.parentElement) {
    e.hidden = false;
    e.style.display = 'block';
  }
  function show(n) {
    box.dataset.chapter = n;
    box.innerHTML = probe.nextChapterHandoffHtml({
      chapter_index: n, request_path: path+n, request_sha256: 'sha',
      response_path: 'other', command_id: 'c'
    }, 'plan');
  }
  for (const n of [2, 3]) {
    show(n);
    box.querySelector('[data-next-chapter-action="copy-handoff"]').click();
    await tick();
    results['message'+n] = value === box.querySelector('textarea').value &&
      value.includes(path+n) && value.includes('sha');
    const btn = [...box.querySelectorAll('button')].find(
      x => x.textContent.includes('Copy request path')
    );
    btn?.click();
    await tick();
    results['path'+n] = value === path+n;
    if (btn && n === 3) {
      deny = true;
      btn.click();
      if (delayed) show(4);
      reject(new Error('denied'));
      await tick();
      results.status = el('status-line').textContent;
      results.selection = getSelection().toString();
    }
  }
  return results;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", type=Path, nargs="+")
    parser.add_argument("--chromium")
    args = parser.parse_args()
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=args.chromium)
        for root in args.roots:
            folder = root / "src/auteur/beginner/browser"
            source = (folder / "app.js").read_text(encoding="utf-8")
            body, marker, _ = source.rpartition("})();")
            if not marker:
                raise ValueError("Expected pinned Beginner app closure")
            for delayed in (False, True):
                page = browser.new_page()
                page.route("**/*", lambda route: route.abort())
                page.set_content((folder / "index.html").read_text(encoding="utf-8"))
                page.add_script_tag(content=body + (
                    "window.probe={state,renderSelectedSceneRealization,nextChapterHandoffHtml};})();"
                ))
                print(root, "replaced" if delayed else "stable", page.evaluate(PROBE, delayed))
                page.close()
        browser.close()


if __name__ == "__main__":
    main()
