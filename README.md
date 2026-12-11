# Domus Lajes — app de agendamento de quadras (MVP / protótipo)

Proposta de app mobile para a Prefeitura de Lajes/RN: reservar horários em espaços esportivos municipais.

## Conceito
- Mapa cinza de Lajes, estilo "ginásio do Pokémon GO": só os locais esportivos têm cor e ficam girando.
- Tocar no local (a própria construção) leva a câmera até ele e abre a aba lateral de reservas: horários -> confirmar -> sucesso.
- Login com CPF + telefone; 1 reserva ativa por pessoa; cadastro único e aprovação pela Secretaria.
- Painel admin (Secretário Marcelo Salviano); modo dia/noite; modo leve 2D.
- Tela: 390x844 (celular).

## Locais
1. Campo Severino Moura do Vale (Estádio Municipal) — futebol. Entrada: prédio creme com base terracota, toldo azul, portão cinza, porta de vidro verde.
2. Ginásio Francisco Canindé Pereira
3. Ginásio Flávio Kantarely
4. Quadra Central Manoel Procópio (Praça Central; Prefeitura amarela ao fundo) — muretas rosa, cobertura em arco, refletores, entrada por portão de metal na LATERAL, placa branca de identificação na frente (é só placa, não portão).
5. Quadra de Esportes Ricardo Benedito de Almeida (Alto da Beleza) — miniatura ilustrativa no demonstrativo, no topo direito do mapa.

## Estrutura
- `prototipo/Joga-Lajes.html` — demonstração interativa para celular em um único arquivo. Abra diretamente no navegador. Reservas rápidas usam blocos de duas horas. Todos os pedidos, inclusive os blocos rápidos, aguardam aprovação no painel da Secretaria. O Kantarely está bloqueado para reforma. Os horários são de exemplo, e os registros são salvos no navegador.
- `prototipo/Apresentacao.html` — prévia do app com nome, polo e horário editáveis para disparar avisos de teste. O atalho de reabertura do Kantarely usa as miniaturas `*-kantarely-reaberto.svg` da mesma pasta. A agenda permanece intacta.
- O demonstrativo aceita cadastro com nome, CPF, endereço, WhatsApp e e-mail. A entrada de moradores e da Secretaria usa o código exibido na tela. Use dados fictícios, pois as contas também ficam armazenadas neste navegador.
- No painel da Secretaria, **Programar atividade** reserva o período para uma modalidade ou evento especial. O mapa mostra a animação e o horário de término, e **Encerrar agora** libera o restante do período. Eventos especiais geram avisos no topo do demonstrativo.
- Quando a Secretaria aprova ou recusa uma solicitação, a conta que fez o pedido recebe um aviso no topo. O aviso abre **Minhas reservas** ao ser tocado.
- `prototipo/` — arquivos do artefato Design (Claude): `*.dc.html` (telas: Main, Login, MapaNoite, Horarios, Confirmar, Sucesso, ModoLeve, Admin, Main8bit), `canvas.json`, SVGs do mapa (`mapa-dia.svg`, `mapa-noite.svg`, `local-*.svg`).
- `gerador/` — scripts Python que desenham o mapa isométrico:
  - `gen_map2.py` cena (construções, venues, hulls de clique)
  - `gen_soft.py` renderizador (modo cinza com `JL_GRAY=1`)
  - `build_main2.py` + `Main2.tpl.html` montam o `Main.dc.html`
  - `gen_map2_8bit.py` versão 8-bit antiga (para comparar)
  - Rodar: `JL_GRAY=1 python3 gen/build_main2.py` (ajuste os caminhos `canvas/project` conforme sua pasta)
- `referencias/versao-8bit-original/` — cópia congelada da versão 8-bit.

## Técnico
- Projeção isométrica: X = 195 + (i-j)*16, Y = 96 + (i+j)*8 - k*11 (grade 40x40).
- Áreas clicáveis por clip-path (hexágonos); câmera = CSS translate + perspective + rotateX + scale, transição 1.1s.
- App real: usar MapLibre/Mapbox com OSM em estilo cinza (o mapa aqui é desenhado à mão).

## Decisões em aberto
- Regra de cancelamento / falta; mostrar nome de quem reservou; horários reais de funcionamento.
- Confirmar que o campo é mesmo o Campo Severino Moura do Vale e a posição real do Canindé.
- Lado exato da entrada da Quadra Central (hoje: lateral voltada para a frente).
- Animações/câmera nunca foram vistas rodando por mim, só imagens estáticas.
