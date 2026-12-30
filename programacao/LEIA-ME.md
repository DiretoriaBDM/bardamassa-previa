# Programação do site

O site lê `programacao.json` (na raiz). Esse arquivo sai do doc "09 - PROGRAMAÇÃO ESPORTIVA" do projeto:

    python3 programacao/gerar.py doc09.md

| Arquivo | Para que serve |
|---|---|
| gerar.py | Lê as tabelas dos meses do doc 09, confere (dia da semana, horário, escudo, competição, horário da casa) e grava programacao.json. Com erro, não grava nada |
| complementos.json | O que o doc 09 não traz em tabela: rodada e local dos jogos do Galo, horário especial da casa, nota do Google |
| ligas.json, times.json | Cadastro de competições e de escudos. Novo: acrescentar uma linha |
| logos.py | O robô "Programação do site" baixa as logos que faltarem para a pasta logos/ |

Ingressos: quando a Ticketwork abre a venda de um jogo do Galo, o botão do jogo muda sozinho (vem do eventos.json, de hora em hora).
