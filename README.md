# docker_postgres

## 初期設定

コンテナ起動
```
sudo rm -rf db_data
docker compose build --no-cache
docker compose up -d
```

Webサーバ疎通確認
```
curl localhost:8000
```

※ 疎通確認が失敗した場合は再度ビルドし再度、起動を実行
```
docker compose down
docker compose build --no-cache
docker compose up -d
```


データベース作成
```
docker compose exec db psql -U postgres -d ecbooks -c "CREATE DATABASE ebooks"
```

Extensionの設定
```
docker compose exec db psql -U postgres -d ecbooks -c "CREATE EXTENSION pg_bigm"
```

マイグレーションファイルを作成
```
docker compose exec app python manage.py makemigrations book
```

マイグレーション内容を確認
```
docker compose exec app python manage.py showmigrations
```

マイグレーション実行
```
docker compose exec app python manage.py migrate
```

マイグレーション結果を確認
```
docker compose exec app python manage.py showmigrations
```

トップページ表示
```
http://<server>:8000
```

#### ※データがないのでトップページには「検索結果がありません」と表示されます。


---
## 後始末
コンテナの停止、イメージ削除
```
docker compose down --rmi all --volumes --remove-orphans
docker image prune -f
```