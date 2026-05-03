# Rotina: Musica da Semana (Spotify)

## Como executar
Abra esta rotina no Claude Code (com ferramentas de browser habilitadas) e execute o prompt abaixo.

---

## Prompt

Primeiro, execute o seletor de músicas desta semana:

```bash
cd musica_da_semana && python3 pick_songs.py
```

Use a lista de músicas impressa pelo script (5 MPB + 5 internacionais) como a seleção desta semana. Não substitua nem invente outras músicas — use exatamente o que o script retornou.

Agora, com essa lista em mãos, crie a playlist no Spotify:

1. Use as ferramentas do navegador para abrir https://open.spotify.com
2. Tire um screenshot para verificar se o usuário já está logado.
   - Se NÃO estiver logado: envie a mensagem "Oi! Tentei criar sua playlist 'Musica da Semana' no Spotify, mas você precisa estar logado no Spotify Web (open.spotify.com) para eu conseguir criar. Faça login e me avise que crio a playlist pra você!" — e então pare.
   - Se estiver logado: continue.
3. Clique no botão "+" ou "Criar playlist" na barra lateral esquerda.
4. Dê à playlist o nome "Musica da Semana".
5. Salve/confirme a criação da playlist.
6. Pesquise e adicione exatamente as 10 músicas retornadas pelo script.
7. Tire um screenshot confirmando que a playlist foi criada com as músicas.
8. Envie a mensagem: "✅ Sua playlist 'Musica da Semana' foi criada no Spotify com 10 músicas para curtir o fim de semana! Bom fim de semana! 🎵" e liste as 10 músicas adicionadas (com os nomes dos artistas).

Se em algum momento o Spotify pedir login ou mostrar um erro, notifique o usuário e pare.
