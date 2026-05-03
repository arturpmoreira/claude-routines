# Rotina: Musica da Semana (Spotify)

## Pré-requisito
Antes de executar esta rotina, rode o seletor de músicas para obter as faixas desta semana (sem repetir as últimas 4 semanas):

```bash
cd musica_da_semana
python3 pick_songs.py
```

O script imprimirá 5 músicas MPB + 5 internacionais sorteadas e atualizará `used_songs.json` automaticamente.

---

## Prompt da Rotina

Seu objetivo é abrir o Spotify Web Player no navegador e criar uma nova playlist chamada "Musica da Semana" com 10 músicas curadas, perfeitas para o clima de fim de semana.

A playlist é para um homem de 40 anos. O estilo musical é uma mistura de MPB e música internacional — relaxante, soulful e perfeito para um fim de semana em casa ou para sair.

Passos:
1. Use as ferramentas do navegador para abrir https://open.spotify.com
2. Tire um screenshot para verificar se o usuário já está logado.
   - Se NÃO estiver logado: envie a mensagem "Oi! Tentei criar sua playlist 'Musica da Semana' no Spotify, mas você precisa estar logado no Spotify Web (open.spotify.com) para eu conseguir criar. Faça login e me avise que crio a playlist pra você!" — e então pare.
   - Se estiver logado: continue.
3. Clique no botão "+" ou "Criar playlist" na barra lateral esquerda.
4. Dê à playlist o nome "Musica da Semana".
5. Salve/confirme a criação da playlist.
6. Pesquise e adicione exatamente as 10 músicas listadas abaixo — **use esta lista, não invente outras**:

<<SONGS_THIS_WEEK>>

7. Tire um screenshot confirmando que a playlist foi criada com as músicas.
8. Envie a mensagem: "✅ Sua playlist 'Musica da Semana' foi criada no Spotify com 10 músicas para curtir o fim de semana! Bom fim de semana! 🎵" e liste as 10 músicas adicionadas (com os nomes dos artistas).

Se em algum momento o Spotify pedir login ou mostrar um erro, notifique o usuário e pare.

---

## Como usar

1. Rode `python3 pick_songs.py` — ele imprime as músicas e atualiza o histórico.
2. Substitua `<<SONGS_THIS_WEEK>>` no prompt acima pelas músicas impressas pelo script.
3. Execute o prompt no Claude Code (web ou CLI) com as ferramentas de browser habilitadas.
