# dotfiles の作業ルール

このリポジトリは公開されています。chezmoi の管理元は `home/` です。

## VS Code の設定を変更する

- 共通設定は `home/` の管理元、端末固有の設定は適用先ホームの `.config/chezmoi/vscode-local/` を編集する。反映先を直接編集した変更は、次の `chezmoi apply` で上書きされることがある。
- 共通のユーザー設定は `home/.chezmoidata/vscode-settings.json`、公開 MCP サーバー定義は `home/.chezmoidata/vscode-mcp.json` を編集する。
- VS Code が実際に読む `settings.json` と `mcp.json` には端末固有の値が展開される。これらを丸ごとコピーしたり、`chezmoi add` や `chezmoi re-add` で取り込んだりしない。VS Code の画面で変更した設定を保存するときは、公開できる変更項目だけを共通設定へ移す。
- キーバインド、スニペット、プロファイルは内容を確認し、公開できるファイルだけを個別に取り込む。VS Code のユーザーディレクトリは再帰的に取り込まない。

## OS ごとの復元範囲を維持する

- Windows と macOS は各 OS の VS Code ユーザー設定を復元する。WSL は任意で追加し、リモート設定と WSL 側に入る拡張機能を復元する。
- 拡張機能一覧のバージョンは参照用。復元スクリプトは拡張機能 ID で未導入のものをインストールし、導入後は VS Code の自動更新を使う。復元時のインストール指定に `@バージョン` を付けない。

## 端末固有の情報を扱う

- 認証情報、MCP の認証ヘッダー、内部 URL、ローカルのホスト名や端末固有パスは、適用先ホームの `.config/chezmoi/vscode-local/` に分離する。このディレクトリや手元のバックアップはリポジトリへ追加しない。
- `chezmoi cat` や `chezmoi diff` の出力には端末固有の値が含まれ得る。確認時は必要な項目に絞り、認証情報や内部の接続情報をログ、PR、回答に載せない。

## 確認する

- 対象 OS の chezmoi で差分を確認する。適用した場合は `chezmoi verify` で確認する。
- 公開前に差分をレビューし、Gitleaks で検査する。Gitleaks の検出結果に出ない内部 URL、端末固有パス、認証設定も確認する。
- 利用者向けの手順と管理対象外の詳細は [README.md](README.md) を参照する。
