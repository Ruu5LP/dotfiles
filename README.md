# Dotfiles

chezmoi で VS Code Stable の設定を管理します。Windows と WSL は同じリポジトリを使い、それぞれの環境で chezmoi を実行します。chezmoi の管理元は [`home/`](home/) です。他のツールの設定もここに追加できます。

## 新しい PC で復元する

### Windows

PowerShell で実行します。先に VS Code Stable と Git をインストールします。

```powershell
winget install --id twpayne.chezmoi --exact
# PATH を読み込むため、新しい PowerShell で続ける
chezmoi init Ruu5LP
chezmoi diff
chezmoi apply
chezmoi verify
```

Windows では `%USERPROFILE%\AppData\Roaming\Code\User` を対象にしています。エディター用の [JetBrains Mono](https://www.jetbrains.com/lp/mono/) は Windows に別途登録します。フォントが未登録の間は Consolas にフォールバックします。

### WSL

先に Windows の VS Code に [WSL 拡張](https://code.visualstudio.com/docs/remote/wsl)を入れ、WSL ターミナルから `code --version` が実行できることを確認します。WSL に Git と [chezmoi](https://www.chezmoi.io/install/) をインストールし、WSL から実行します。

```bash
chezmoi init Ruu5LP
chezmoi diff
chezmoi apply
chezmoi verify
```

WSL モードの VS Code は Windows 側のユーザー設定を使います。WSL 側では `~/.vscode-server/data/Machine/settings.json` と WSL の拡張機能を復元します。PHP CLI が PATH にあれば、そのパスを `php.validate.executablePath` に設定します。PHP 自体は別途導入してください。

Linux デスクトップでは `~/.config/Code/User` の設定ファイルを適用できます。拡張機能の自動復元の対象は Windows と WSL です。

既存環境に導入するときは、適用する前に VS Code の設定をバックアップし、次項の端末固有設定を切り分けてください。公開設定だけで復元する場合は、端末固有ファイルの作成は不要です。

## 管理対象

| 対象 | 管理方法 |
| --- | --- |
| ユーザー設定 | [公開用の設定](home/.chezmoidata/vscode-settings.json)を `settings.json` へ展開します。 |
| キーバインド | `keybindings.json` を管理します。取り込み時に独自設定がなかったため空の配列から開始します。 |
| ユーザースニペット | `snippets/` に追加したファイルを管理します。取り込み時にユーザースニペットはありませんでした。 |
| 拡張機能 | [拡張機能一覧](home/.chezmoidata/vscode-extensions.json)で Windows と WSL の `ID@バージョン` を記録します。 |
| プロファイル | 既定プロファイルの構成を上記のファイルで復元します。取り込み時にユーザー作成プロファイルはありませんでした。 |
| MCP | [公開サーバー定義](home/.chezmoidata/vscode-mcp.json)を `mcp.json` へ展開します。認証情報は下記の端末内ファイルで管理します。 |

拡張機能は初回と一覧が変わったときに復元します。指定バージョンが導入済みならスキップします。一覧にない拡張機能は削除しません。VS Code の通常の自動更新は有効なままなので、一覧は復元時点のバージョンを表します。手動で削除した拡張機能は `code --install-extension 発行元.拡張名@バージョン` で復元できます。Windows PowerShell と WSL のそれぞれで `code --list-extensions --show-versions` を実行すると、一覧を更新するための現在値を取得できます。Marketplace から指定バージョンが配布されていることが前提です。

新しいカスタムプロファイルを共有する場合は、VS Code の **Profiles: Export Profile** で保存し、内容を確認した `.code-profile` を [`profiles/`](profiles/) に追加します。復元先では **Profiles: Import Profile** で読み込みます。端末固有の設定や認証情報を含むプロファイルは端末内に保存します。

## 端末に残す設定

chezmoi の適用先ホームにある `.config/chezmoi/vscode-local/` に、必要な JSON オブジェクトだけを置きます。Windows 用のファイルは Windows のホーム、WSL 用のファイルは WSL のホームに置きます。

| 端末内ファイル | 保存する内容 |
| --- | --- |
| Windows の `settings.json` | UNC 許可ホスト、端末固有のターミナルプロファイル、MCP サンプリング・開発環境固有のパスなど |
| Windows の `mcp.json` | ローカル・非公開 MCP サーバー、認証ヘッダー、個人用の入力定義 |
| WSL の `remote-settings.json` | PHP の実行パスなど、WSL 固有設定の上書き |

同名キーは端末側を優先します。たとえば公開 MCP サーバーに認証設定が必要なら、端末側の `mcp.json` の `servers` 内で同じサーバー ID の下にヘッダーを定義します。認証入力は可能なら VS Code の `promptString` と `password: true` を使い、資格情報は機密ストレージで管理します。

VS Code のログ、履歴、ワークスペースの信頼状態、各種キャッシュ、利用中のセッション、ローカル MCP の実行環境、手元のバックアップは管理対象外です。MCP の認証が必要な場合は復元先でサインインします。

## 普段の運用

公開する共通設定は `home/.chezmoidata/` で編集します。キーバインドやスニペットのように公開できるファイルは `chezmoi edit <対象パス>` で編集できます。新規のスニペットを取り込むときは、内容を確認してファイル単位で `chezmoi add <対象パス>` を使います。端末内情報を展開した `settings.json` と `mcp.json` を丸ごと取り込む操作は避けてください。

```bash
chezmoi managed
chezmoi status
chezmoi diff
chezmoi apply
chezmoi verify
```

もう一方の端末から変更を取得するには `chezmoi git pull --ff-only` のあと `chezmoi diff` と `chezmoi apply` を実行します。作業前に `chezmoi source-path` で管理元を確認できます。端末内の値が含まれる可能性があるため、`chezmoi diff` の出力をそのまま共有しないでください。

## 公開前の確認

コミットする端末に [Gitleaks](https://github.com/gitleaks/gitleaks) を入れ、リポジトリで `git config core.hooksPath .githooks` を実行します。フックはコミット前にステージ済み差分、Push 前にコミット履歴を検査します。Gitleaks が検出できない内部 URL や個人パスもあるため、ステージ済みの差分は目視でも確認してください。

```bash
git diff --cached
gitleaks git --staged --redact=100 --no-banner
gitleaks git --log-opts=--all --redact=100 --no-banner
```
