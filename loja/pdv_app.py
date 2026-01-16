import csv
from datetime import datetime 
import eel 
import os 

CATALOGO = {}

# --- LEITURA INICIAL ---
def carregar_precos():
    global CATALOGO
    CATALOGO = {} 
    try:
        with open('precos.csv', mode='r', encoding='utf-8') as arquivo_csv:
            leitor = csv.DictReader(arquivo_csv)
            for linha in leitor:
                codigo = linha['CODIGO']
                CATALOGO[codigo] = {
                    'nome': linha['NOME'],
                    'preco': float(linha['PRECO'])
                }
        print("Catálogo atualizado.")
    except FileNotFoundError:
        with open('precos.csv', mode='w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['CODIGO', 'NOME', 'PRECO'])
        print("Arquivo precos.csv criado.")
    except Exception as e:
        print(f"ERRO ao carregar: {e}")

# --- FUNÇÕES EXPOSTAS ---

@eel.expose
def buscar_produtos_python(termo):
    termo = str(termo).lower().strip()
    resultados = []
    
    if not termo:
        count = 0
        for codigo, dados in CATALOGO.items():
            resultados.append({'codigo': codigo, 'nome': dados['nome'], 'preco': dados['preco']})
            count += 1
            if count >= 100: break 
        return resultados

    for codigo, dados in CATALOGO.items():
        if termo in dados['nome'].lower() or termo == str(codigo):
            resultados.append({'codigo': codigo, 'nome': dados['nome'], 'preco': dados['preco']})
            if len(resultados) >= 10: break
    return resultados

@eel.expose
def cadastrar_produto_python(codigo, nome, preco):
    try:
        if codigo in CATALOGO:
            return {'sucesso': False, 'msg': 'Código já existe!'}

        with open('precos.csv', mode='a', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([codigo, nome, preco])
        
        carregar_precos()
        return {'sucesso': True, 'msg': 'Produto cadastrado!'}
    except Exception as e:
        return {'sucesso': False, 'msg': str(e)}

@eel.expose
def atualizar_produto_python(codigo, novo_nome, novo_preco):
    try:
        if codigo not in CATALOGO:
            return {'sucesso': False, 'msg': 'Produto não encontrado!'}
        
        CATALOGO[codigo]['nome'] = novo_nome
        CATALOGO[codigo]['preco'] = float(novo_preco)
        
        with open('precos.csv', mode='w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['CODIGO', 'NOME', 'PRECO']) 
            for cod, dados in CATALOGO.items():
                writer.writerow([cod, dados['nome'], dados['preco']])
                
        return {'sucesso': True, 'msg': 'Produto alterado com sucesso!'}
    except Exception as e:
        return {'sucesso': False, 'msg': f"Erro ao salvar: {str(e)}"}

@eel.expose
def excluir_produto_python(codigo):
    try:
        if codigo not in CATALOGO:
            return {'sucesso': False, 'msg': 'Produto não encontrado!'}
        
        del CATALOGO[codigo]
        
        with open('precos.csv', mode='w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['CODIGO', 'NOME', 'PRECO']) 
            for cod, dados in CATALOGO.items():
                writer.writerow([cod, dados['nome'], dados['preco']])
        
        return {'sucesso': True, 'msg': 'Produto excluído com sucesso!'}
    except Exception as e:
        return {'sucesso': False, 'msg': f"Erro ao excluir: {str(e)}"}

@eel.expose
def carregar_historico_vendas():
    vendas = []
    try:
        with open('vendas.csv', mode='r', encoding='utf-8') as f:
            leitor = csv.reader(f)
            try: next(leitor) 
            except: pass
            for linha in leitor:
                if len(linha) >= 4:
                    vendas.append({
                        'id': linha[0], 'data': linha[1], 'itens': linha[2], 'total': linha[3]
                    })
        return vendas[::-1]
    except FileNotFoundError:
        return []

# --- FUNÇÃO DE IMPRESSÃO AJUSTADA (LARGURA 40) ---
def gerar_texto_cupom(id_venda, data, itens_str, total_venda):
    LARGURA = 40 # Reduzido para evitar quebra de linha se a fonte for grande
    
    cabecalho = [
        "AEC TINTAS".center(LARGURA),
        "Tel: (11) 2041.4172".center(LARGURA),
        "-" * LARGURA,
        f"VENDA: {id_venda:<8} DATA: {data}",
        "-" * LARGURA,
        "ITEM                          TOTAL".rjust(LARGURA),
        # Removida linha extra para economizar papel
    ]
    
    corpo_itens = []
    itens_lista = itens_str.split(';')
    
    for item in itens_lista:
        try:
            codigo_display = "000"
            if '|' in item:
                partes_cod = item.split('|', 1)
                codigo_display = partes_cod[0]
                resto = partes_cod[1]
            else:
                resto = item 
            
            partes = resto.rsplit(' (', 1)
            nome = partes[0]
            dados = partes[1].replace(')', '') 
            
            qtd_str, unit_str = dados.split('x')
            qtd = float(qtd_str.strip())
            unit = float(unit_str.strip())
            total_item = qtd * unit
            
            # Formatação BR
            qtd_fmt = f"{qtd}".replace('.', ',')
            unit_fmt = f"{unit:.2f}".replace('.', ',')
            total_fmt = f"{total_item:.2f}".replace('.', ',')
            
            # LINHA 1: Nome (truncado em 40 chars)
            corpo_itens.append(f"{nome[:LARGURA]}")
            
            # LINHA 2: Compacta "COD QTD x UNIT TOTAL"
            # Ex: "1001 2 x 50,00 100,00"
            detalhe_calc = f"{qtd_fmt}x{unit_fmt}"
            
            linha_det = f" {codigo_display:<6} {detalhe_calc}"
            
            espacos = LARGURA - len(linha_det) - len(total_fmt) - 1
            if espacos < 1: espacos = 1
            
            corpo_itens.append(f"{linha_det}{'.' * espacos} {total_fmt}")
        except:
            corpo_itens.append(item[:LARGURA])

    rodape = [
        "-" * LARGURA,
        f"TOTAL: R$ {str(total_venda).replace('.', ',')}".rjust(LARGURA),
        "-" * LARGURA,
        "SEM VALOR FISCAL".center(LARGURA),
        "\n\n" # Apenas 2 quebras no final
    ]
    
    return "\n".join(cabecalho + corpo_itens + rodape)

@eel.expose
def reimprimir_cupom(id_venda):
    try:
        venda_encontrada = None
        with open('vendas.csv', mode='r', encoding='utf-8') as f:
            leitor = csv.reader(f)
            next(leitor, None)
            for linha in leitor:
                if linha[0] == str(id_venda):
                    venda_encontrada = linha
                    break
        
        if venda_encontrada:
            texto = gerar_texto_cupom(venda_encontrada[0], venda_encontrada[1], venda_encontrada[2], venda_encontrada[3])
            nome_arquivo = f"cupom_{id_venda}.txt"
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                f.write(texto)
            os.startfile(nome_arquivo, "print")
            return {'sucesso': True, 'msg': 'Enviado para impressora!'}
        else:
            return {'sucesso': False, 'msg': 'Venda não encontrada.'}

    except Exception as e:
        return {'sucesso': False, 'msg': f"Erro: {e}"}

def obter_proximo_id():
    try:
        with open('vendas.csv', mode='r', encoding='utf-8') as f:
            return sum(1 for line in f) 
    except: return 1

@eel.expose 
def salvar_venda(cesta_detalhada, valor_total, imprimir=True):
    id_venda = obter_proximo_id()
    data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    
    itens_lista = []
    for item in cesta_detalhada:
        cod = item.get('codigo')
        qtd = item.get('quantidade')
        nome = item.get('nome')
        preco = item.get('preco')
        tag = "" if cod != 'AVULSO' else " [A]"
        itens_lista.append(f"{cod}|{nome}{tag} ({qtd} x {preco:.2f})")

    itens_fmt = ";".join(itens_lista)
    total_str = f"{valor_total:.2f}"
    
    try:
        if not os.path.exists('vendas.csv'):
            with open('vendas.csv', mode='w', encoding='utf-8', newline='') as f:
                csv.writer(f).writerow(['ID', 'DATA', 'ITENS', 'TOTAL'])

        with open('vendas.csv', mode='a', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([id_venda, data_hora, itens_fmt, total_str])
        
        if imprimir:
            try:
                texto_cupom = gerar_texto_cupom(id_venda, data_hora, itens_fmt, total_str)
                with open("ultimo_cupom.txt", 'w', encoding='utf-8') as f:
                    f.write(texto_cupom)
                os.startfile("ultimo_cupom.txt", "print")
            except: pass 

        return True
    except Exception as e:
        print(f"Erro: {e}")
        return False

# --- INÍCIO ---
carregar_precos()
eel.init('web') 
eel.start('main.html', size=(1100, 750))