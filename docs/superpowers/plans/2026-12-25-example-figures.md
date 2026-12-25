# API リファレンスへのグラフ埋め込み Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** docstring の例をビルド時に実行し、できたグラフを API リファレンスの例の直後に埋め込む。

**Architecture:** `docs/_ext/example_figures.py` が Sphinx の `doctree-read` イベントで API 項目内の Python コードを探し、実行結果の `fig` を raw HTML ノードとして挿入する。例が単体で動くことは `test/test_docs.py` でも確認する。

**Tech Stack:** Sphinx、docutils、plotly（いずれも導入済み）

**Spec:** `docs/superpowers/specs/2026-12-25-example-figures-design.md`

## Global Constraints

- 依存パッケージを追加しない
- Python >= 3.11
- docs は `sphinx-build -W --keep-going` で警告なしにビルドできること
- `docs/superpowers/` は Sphinx のビルド対象から外す

## Review Focus

- 例がエラーになる → どの API の例かが分かる警告が出て、ビルド自体は最後まで進む（Task 2）
- `fig` のない例 → 何も埋め込まず、警告も出さない（Task 2）
- 例がファイルを書き出す → 作業フォルダに残らない（Task 1）
- 1 ページに複数のグラフ → plotly.js の読み込みは 1 回、div の id は重複しない（Task 2）
- API 項目の外にある Python コード → 実行しない（Task 2）

---

### Task 1: 例の実行と、docstring の例の修正

**Files:**
- Create: `docs/_ext/example_figures.py`
- Modify: `plotly_extend_wrapper/wrapper.py`, `plotly_extend_wrapper/updater.py`, `plotly_extend_wrapper/common.py`（docstring のみ）
- Test: `test/test_docs.py`

**Interfaces:**
- Produces: `run_example(code: str) -> plotly.graph_objects.Figure | None`

- [ ] `test_docs.py` に追加: 全公開 API に Python の例があり `run_example` で実行できる。`wrapper` と `updater` の API は `Figure` を返す
- [ ] `test_docs.py` に追加: ファイルを書き出す例を実行しても、カレントフォルダが変わらず、ファイルも残らない
- [ ] `run_example` がないため失敗することを確認し、一時フォルダでの `exec` として実装する。標準出力は捨てる
- [ ] 上記 3 件だけが `NameError` で失敗することを確認し、docstring を直して全件成功させる。画像出力は Chrome が必要なのでコメントで示す
- [ ] コミット

### Task 2: グラフの埋め込み

**Files:**
- Modify: `docs/_ext/example_figures.py`, `docs/conf.py`
- Test: `test/test_docs_example_figures.py`

**Interfaces:**
- Consumes: `run_example`
- Produces: `setup(app)`。グラフの div の id は `example-<API 名>-<ページ内の連番>`

- [ ] 小さな Sphinx プロジェクトをビルドするテストを書く（Review Focus の Task 2 の 4 点と、コードの直後に入ること）
- [ ] 失敗を確認してから、`doctree-read` のハンドラーと `setup` を実装する
- [ ] `docs/conf.py` に拡張を登録し、`exclude_patterns` に `superpowers` を加える
- [ ] 実際の docs を `-W` でビルドし、`wrapper` と `updater` の全 API にグラフがあることを確認する
- [ ] コミット

### Task 3: 説明の更新と表示確認

**Files:**
- Modify: `README.md`, `docs/source/introduction.md`

- [ ] README の Documentation に「docstring の Python の例はビルド時に実行され、`fig` が埋め込まれる」と書く
- [ ] Introduction から API リファレンスのグラフへ案内する
- [ ] ブラウザーで表示を確認する（全グラフの描画、本文幅からのはみ出し、狭い画面、コンソールエラー）
- [ ] コミット
