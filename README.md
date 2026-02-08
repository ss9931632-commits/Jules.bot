# Bot de Day Trader para Xtation5 (Forex)

Este é um bot de trading desenvolvido em Python para operar na plataforma Xtation5 (XTB).
Ele utiliza uma estratégia baseada em RSI, Volume e Mudança de Estrutura (Swing High/Low).

## Funcionalidades
- **Conector XTB xAPI**: Implementação do protocolo padrão de sockets JSON da XTB.
- **Modo Simulação (Mock)**: Permite testar a estratégia sem conectar na API real (útil pois o acesso à API pode estar restrito).
- **Indicadores**:
  - RSI (14 períodos)
  - Média Móvel de Volume (20 períodos)
  - Detecção de Swing High/Low (Janela de 5 candles)

## Estratégia
- **Compra (Long)**:
  - RSI < 30 (Sobrevenda)
  - Volume > 1.5x Média de Volume (Pico de volume)
  - Preço (Close) rompe acima do último Swing High confirmado.
- **Venda (Short)**:
  - RSI > 70 (Sobrecompra)
  - Volume > 1.5x Média de Volume
  - Preço (Close) rompe abaixo do último Swing Low confirmado.

## Instalação

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Como Usar

### Modo Simulação (Padrão)
Executa o bot com dados gerados aleatoriamente para verificar a lógica.
```bash
python3 main.py
```

### Modo Real
**Atenção**: O acesso à API da XTB (xapi.xtb.com) pode estar desabilitado ou requerer configurações específicas de servidor. Verifique o host correto na sua área de cliente.

Para rodar em modo real, forneça suas credenciais:
```bash
python3 main.py --live --user SEU_ID --password SUA_SENHA --symbol EURUSD
```
Ou via variáveis de ambiente:
```bash
export XTB_USER=12345
export XTB_PASSWORD=secret
python3 main.py --live
```

## Estrutura do Código
- `src/xapi.py`: Conector real.
- `src/mock_connector.py`: Conector simulado.
- `src/strategy.py`: Lógica de trading.
- `src/indicators.py`: Cálculos matemáticos.
