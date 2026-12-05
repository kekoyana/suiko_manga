# 水滸伝 漫画書庫

中国の古典『水滸伝』を、日本語のフルカラー漫画で読む書庫です。ChatGPTで脚本・画像を制作し、作者が確認して公開しています。

[漫画を読む](https://suiko-manga.kekoyana.workers.dev/)

第1〜62回、全2,523ページを収録しています。百二十回本の全120回を順次制作・追加します。第63回以降は未収録です。

「回を選ぶ」から各回を開けます。横読み・縦読み・拡大に対応し、読書位置から続きを読めます。

## Cloudflareへの公開

リーダーと目録を Workers Static Assets で公開し、`public/assets/` の画像を R2 の `suiko-manga-images` に保管します。R2 バケットは非公開で、Worker が既存の `/assets/…` URL で画像を配信します。

GitHub Actions の自動デプロイには、リポジトリの Actions 変数に `CLOUDFLARE_ACCOUNT_ID`、`main` ブランチ限定の GitHub Environment `cloudflare-production` のシークレットに `CLOUDFLARE_API_TOKEN`、`R2_ACCESS_KEY_ID`、`R2_SECRET_ACCESS_KEY` を登録します。Workers のトークンには対象アカウントの Workers Scripts 編集権限、R2 のキーには画像用バケットのオブジェクト読み書き権限が必要です。

手元から公開する場合は、上記の Cloudflare 認証情報を環境変数に設定し、R2 キーは `AWS_ACCESS_KEY_ID` と `AWS_SECRET_ACCESS_KEY` として渡します。rclone をインストールしてから次の順で実行します。

```sh
python3 scripts/validate-public.py
node --test tests/reader.test.cjs
bash scripts/sync-cloudflare-images.sh
npx --yes wrangler@4.169.0 deploy
```
