# Dotfiles

chezmoi で Windows と macOS の VS Code Stable をセットアップします。Windows は WSL なしで使えます。WSL を使う場合は、同じリポジトリからリモート環境用の設定も適用できます。chezmoi の管理元は [`home/`](home/) です。他のツールの設定もここに追加できます。

## 新しい PC で復元する

### Windows

PowerShell で実行します。PATH で見つかるツールはスキップし、WinGet が検出した導入済みパッケージのバージョンも維持します。

```powershell
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    winget install --id Git.Git --exact --no-upgrade
}
if (-not (Get-Command code -ErrorAction SilentlyContinue)) {
    winget install --id Microsoft.VisualStudioCode --exact --no-upgrade
}
if (-not (Get-Command chezmoi -ErrorAction SilentlyContinue)) {
    winget install --id twpayne.chezmoi --exact --no-upgrade
}
if (-not (Get-Command mise -ErrorAction SilentlyContinue)) {
    winget install --id jdx.mise --exact --no-upgrade
}
```

PATH を読み込むため、新しい PowerShell で続けます。

```powershell
chezmoi init Ruu5LP
chezmoi diff
chezmoi apply
chezmoi verify

Push-Location (chezmoi source-path)
mise install gitleaks
mise exec -- gitleaks version
git config core.hooksPath .githooks
Pop-Location
```

Windows の標準インストール先である `%USERPROFILE%\AppData\Roaming\Code\User` を対象にしています。エディター用の [JetBrains Mono](https://www.jetbrains.com/lp/mono/) は Windows に別途登録します。

### macOS

[Homebrew](https://brew.sh/) を使ってターミナルから実行します。

```bash
command -v git >/dev/null || HOMEBREW_NO_INSTALL_UPGRADE=1 brew install git
command -v chezmoi >/dev/null || HOMEBREW_NO_INSTALL_UPGRADE=1 brew install chezmoi
command -v mise >/dev/null || HOMEBREW_NO_INSTALL_UPGRADE=1 brew install mise
if ! command -v code >/dev/null && [ ! -d "/Applications/Visual Studio Code.app" ] && [ ! -d "$HOME/Applications/Visual Studio Code.app" ]; then
  HOMEBREW_NO_INSTALL_UPGRADE=1 brew install --cask visual-studio-code
fi
# JetBrains Mono を別の方法で登録済みの場合は、この行をスキップ
HOMEBREW_NO_INSTALL_UPGRADE=1 brew install --cask font-jetbrains-mono

chezmoi init Ruu5LP
chezmoi diff
chezmoi apply
chezmoi verify

(
  cd "$(chezmoi source-path)"
  mise install gitleaks
  mise exec -- gitleaks version
  git config core.hooksPath .githooks
)
```

設定先は `~/Library/Application Support/Code/User` です。VS Code を `/Applications` 以外に置く場合は、コマンドパレットで **Shell Command: Install 'code' command in PATH** を実行してから適用します。

### WSL を使う場合

Windows 側をセットアップしたあと、Windows の VS Code に [WSL 拡張](https://code.visualstudio.com/docs/remote/wsl)を入れます。WSL ターミナルから `code --version` が実行できる状態で、WSL に Git、[chezmoi](https://www.chezmoi.io/install/)、[mise](https://mise.jdx.dev/installing-mise.html) を導入して実行します。

```bash
chezmoi init Ruu5LP
chezmoi diff
chezmoi apply
chezmoi verify

(
  cd "$(chezmoi source-path)"
  mise install gitleaks
  git config core.hooksPath .githooks
)
```

WSL モードでは Windows 側の VS Code ユーザー設定も読み込まれます。WSL 側では `~/.vscode-server/data/Machine/settings.json` とリモート側の拡張機能を復元します。PHP CLI が PATH にあれば、そのパスを `php.validate.executablePath` に設定します。PHP 自体は別途導入してください。

Linux デスクトップでは `~/.config/Code/User` の設定ファイルを適用できます。拡張機能の自動復元の対象は Windows、macOS、WSL です。

既存環境に導入するときは、適用する前に VS Code の設定をバックアップし、次項の端末固有設定を切り分けてください。公開設定だけで復元する場合は、端末固有ファイルの作成は不要です。

## 管理対象

| 対象 | 管理方法 |
| --- | --- |
| ユーザー設定 | [公開用の設定](home/.chezmoidata/vscode-settings.json)を `settings.json` へ展開します。 |
| キーバインド | `keybindings.json` を管理します。取り込み時に独自設定がなかったため空の配列から開始します。 |
| ユーザースニペット | `snippets/` に追加したファイルを管理します。取り込み時にユーザースニペットはありませんでした。 |
| 拡張機能 | [拡張機能一覧](home/.chezmoidata/vscode-extensions.json)で Windows、macOS、WSL ごとの拡張機能 ID と、最後に確認した安定版のバージョンを記録します。復元に使うのは ID です。 |
| プロファイル | 既定プロファイルの構成を上記のファイルで復元します。取り込み時にユーザー作成プロファイルはありませんでした。 |
| MCP | [公開サーバー定義](home/.chezmoidata/vscode-mcp.json)を `mcp.json` へ展開します。認証情報は下記の端末内ファイルで管理します。 |

初回と一覧が変わったときに、未導入の拡張機能を Marketplace からインストールします。導入済みの拡張機能は、記録上のバージョンに関係なくスキップし、VS Code の自動更新で互換性のある最新版に追従します。この一覧にない拡張機能も削除しません。すぐに更新を確認したいときは、対象の環境で `code --update-extensions` を実行します。現在のバージョンは `code --list-extensions --show-versions` で確認できます。macOS の初期一覧は Windows から移行する共通拡張に絞っています。

新しいカスタムプロファイルを共有する場合は、VS Code の **Profiles: Export Profile** で保存し、内容を確認した `.code-profile` を [`profiles/`](profiles/) に追加します。復元先では **Profiles: Import Profile** で読み込みます。端末固有の設定や認証情報を含むプロファイルは端末内に保存します。

## 端末に残す設定

chezmoi の適用先ホームにある `.config/chezmoi/vscode-local/` に、必要な JSON オブジェクトだけを置きます。Windows 用のファイルは Windows のホーム、macOS 用のファイルは macOS のホーム、WSL 用のファイルは WSL のホームに置きます。

| 端末内ファイル | 保存する内容 |
| --- | --- |
| Windows・macOS の `settings.json` | UNC 許可ホスト、端末固有のターミナルプロファイル、MCP サンプリング・開発環境固有のパスなど |
| Windows・macOS の `mcp.json` | ローカル・非公開 MCP サーバー、認証ヘッダー、個人用の入力定義 |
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

別の端末から変更を取得するには `chezmoi git pull --ff-only` のあと `chezmoi diff` と `chezmoi apply` を実行します。作業前に `chezmoi source-path` で管理元を確認できます。端末内の値が含まれる可能性があるため、`chezmoi diff` の出力をそのまま共有しないでください。

## リポジトリ内のバージョン更新

**Update tool versions** は、毎日 12:23（日本時間）を目安に、Marketplace の拡張機能と GitHub Releases の Gitleaks の安定版を確認します。差分があるときは、拡張機能一覧と `mise.toml` だけを更新する PR を作成します。Gitleaks の新しい指定バージョンは、PR のマージ後に `mise install gitleaks` で取得できます。GitHub Actions 自体の依存関係は Dependabot が週次で確認します。

初回は、ワークフローを既定ブランチに反映したあと、GitHub の **Settings → Actions → General → Workflow permissions** で **Allow GitHub Actions to create and approve pull requests** を有効にします。ワークフローの認証には GitHub が発行する `GITHUB_TOKEN` を使います。Actions タブから手動実行もできます。公開リポジトリに 60 日間アクティビティがない場合、GitHub が定期実行を停止するため、Actions タブから再有効化します。

ローカルで同じ確認を行う場合は、リポジトリのルートで Python 3.11 以降を使います。

```bash
python3 scripts/update-versions.py
git diff -- home/.chezmoidata/vscode-extensions.json mise.toml
```

拡張機能一覧のバージョンは安定版の記録です。実際のインストール時は VS Code が互換性や更新チャネルを判断します。公開 MCP の `version` は Marketplace のメタデータで、リモートサーバーの実行バージョンを固定するものではありません。

## 公開前の確認

[mise.toml](mise.toml) はこのリポジトリで使う [Gitleaks](https://github.com/gitleaks/gitleaks) のバージョンを指定します。mise をシェルに常時有効化しなくても、リポジトリ内で `mise exec -- gitleaks` を使えます。フックはコミット前にステージ済み差分、Push 前にコミット履歴を検査します。Gitleaks が検出できない内部 URL や個人パスもあるため、ステージ済みの差分は目視でも確認してください。

```bash
git diff --cached
mise exec -- gitleaks git --staged --redact=100 --no-banner
mise exec -- gitleaks git --log-opts=--all --redact=100 --no-banner
```
