let cesta = [];

function navegar(tela) {
    document.querySelectorAll('.screen').forEach(el => el.classList.remove('active-screen'));
    document.querySelectorAll('.menu-btn').forEach(el => el.classList.remove('active'));
    document.getElementById(`tela_${tela}`).classList.add('active-screen');
    
    if (tela === 'historico') carregarHistorico();
    if (tela === 'produtos') carregarListaProdutos(); 
}

// --- VENDAS ---
async function buscarProdutos() {
    const termo = document.getElementById('input_busca').value;
    const box = document.getElementById('sugestoes');
    if (termo.length < 2) { box.style.display = 'none'; return; }

    const res = await eel.buscar_produtos_python(termo)();
    box.innerHTML = '';
    if (res.length > 0) {
        box.style.display = 'block';
        res.forEach(p => {
            const div = document.createElement('div');
            div.className = 'suggestion-item';
            div.innerHTML = `<span>${p.nome}</span> <b>R$ ${p.preco.toFixed(2)}</b>`;
            div.onclick = () => {
                addCesta(p.codigo, p.nome, p.preco);
                box.style.display = 'none';
                document.getElementById('input_busca').value = '';
                document.getElementById('input_busca').focus();
            };
            box.appendChild(div);
        });
    } else {
        box.style.display = 'none';
    }
}

function addCesta(cod, nome, preco) {
    const item = cesta.find(i => i.codigo === cod && i.nome === nome);
    if (item) item.quantidade++;
    else cesta.push({ codigo: cod, nome, preco, quantidade: 1 });
    renderCesta();
}

function alterarQtd(index, delta) {
    const item = cesta[index];
    item.quantidade += delta;
    if (item.quantidade <= 0) cesta.splice(index, 1);
    renderCesta();
}

function renderCesta() {
    const tbody = document.getElementById('tabela_cesta');
    tbody.innerHTML = '';
    let total = 0;
    if (cesta.length === 0) document.getElementById('msg_vazio').style.display = 'block';
    else document.getElementById('msg_vazio').style.display = 'none';

    cesta.forEach((item, idx) => {
        total += item.preco * item.quantidade;
        tbody.innerHTML += `
            <tr>
                <td>
                    <div class="qty-control">
                        <button class="qty-btn" onclick="alterarQtd(${idx}, -1)">-</button>
                        <span>${item.quantidade}</span>
                        <button class="qty-btn" onclick="alterarQtd(${idx}, 1)">+</button>
                    </div>
                </td>
                <td>${item.nome}</td>
                <td>R$ ${item.preco.toFixed(2)}</td>
                <td>R$ ${(item.preco * item.quantidade).toFixed(2)}</td>
                <td><button onclick="alterarQtd(${idx}, -999)" style="color:red;border:none;background:none;cursor:pointer">🗑️</button></td>
            </tr>`;
    });
    document.getElementById('valor_total').innerText = `R$ ${total.toFixed(2)}`;
}

async function finalizarVenda() {
    if (cesta.length === 0) return alert("Carrinho vazio!");
    const vaiImprimir = confirm("Deseja IMPRIMIR o cupom desta venda?");
    let total = cesta.reduce((a, b) => a + (b.preco * b.quantidade), 0);
    
    if (await eel.salvar_venda(cesta, total, vaiImprimir)()) {
        alert("Venda realizada com sucesso!");
        cesta = [];
        renderCesta();
    } else {
        alert("Erro ao salvar.");
    }
}

// --- HISTÓRICO ---
async function carregarHistorico() {
    const tbody = document.getElementById('lista_historico');
    tbody.innerHTML = '<tr><td colspan="5">Carregando...</td></tr>';
    const vendas = await eel.carregar_historico_vendas()();
    tbody.innerHTML = '';
    if (vendas.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5">Nenhuma venda registrada.</td></tr>';
        return;
    }
    vendas.forEach(v => {
        let resumoItens = v.itens.length > 50 ? v.itens.substring(0, 50) + '...' : v.itens;
        tbody.innerHTML += `
            <tr>
                <td>#${v.id}</td>
                <td>${v.data}</td>
                <td title="${v.itens}">${resumoItens}</td>
                <td>R$ ${v.total}</td>
                <td>
                    <button class="btn-reprint" onclick="reimprimir(${v.id})"><i class="fas fa-print"></i></button>
                </td>
            </tr>`;
    });
}
async function reimprimir(id) {
    const res = await eel.reimprimir_cupom(id)();
    alert(res.msg);
}

// --- GESTÃO DE PRODUTOS ---
async function carregarListaProdutos() {
    document.getElementById('busca_gestao').value = ''; 
    await filtrarProdutosGestao();
}
async function filtrarProdutosGestao() {
    const termo = document.getElementById('busca_gestao').value;
    const tbody = document.getElementById('lista_produtos_cadastrados');
    const produtos = await eel.buscar_produtos_python(termo)();
    tbody.innerHTML = '';
    if (produtos.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4">Nenhum produto encontrado.</td></tr>';
        return;
    }
    produtos.forEach(p => {
        tbody.innerHTML += `
            <tr>
                <td>${p.codigo}</td>
                <td>${p.nome}</td>
                <td>R$ ${p.preco.toFixed(2)}</td>
                <td>
                    <button class="btn-edit" onclick="abrirEditarProduto('${p.codigo}', '${p.nome}', ${p.preco})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-delete" onclick="excluirProduto('${p.codigo}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>`;
    });
}
async function salvarNovoProduto() {
    const codigo = document.getElementById('cad_codigo').value;
    const nome = document.getElementById('cad_nome').value;
    const preco = document.getElementById('cad_preco').value;
    if (!codigo || !nome || !preco) return alert("Preencha tudo!");
    const res = await eel.cadastrar_produto_python(codigo, nome, parseFloat(preco))();
    alert(res.msg);
    if (res.sucesso) {
        document.getElementById('cad_codigo').value = '';
        document.getElementById('cad_nome').value = '';
        document.getElementById('cad_preco').value = '';
        carregarListaProdutos();
    }
}
function abrirEditarProduto(codigo, nome, preco) {
    document.getElementById('edit_codigo').value = codigo;
    document.getElementById('edit_nome').value = nome;
    document.getElementById('edit_preco').value = preco;
    document.getElementById('modalEditar').style.display = 'block';
}
function fecharModalEditar() { document.getElementById('modalEditar').style.display = 'none'; }
async function salvarEdicaoProduto() {
    const codigo = document.getElementById('edit_codigo').value;
    const nome = document.getElementById('edit_nome').value;
    const preco = document.getElementById('edit_preco').value;
    if (!nome || !preco) return alert("Preencha os campos!");
    const res = await eel.atualizar_produto_python(codigo, nome, preco)();
    alert(res.msg);
    if (res.sucesso) { fecharModalEditar(); carregarListaProdutos(); }
}

// --- FUNÇÃO EXCLUIR (NOVA) ---
async function excluirProduto(codigo) {
    if (confirm(`Tem certeza que deseja EXCLUIR o produto código ${codigo}?`)) {
        const res = await eel.excluir_produto_python(codigo)();
        alert(res.msg);
        if (res.sucesso) {
            carregarListaProdutos();
        }
    }
}

// --- MODAL AVULSO ---
function abrirModalAvulso() { document.getElementById('modalAvulso').style.display = 'block'; }
function fecharModalAvulso() { document.getElementById('modalAvulso').style.display = 'none'; }
function adicionarAvulso() {
    const nome = document.getElementById('avulso_nome').value;
    const preco = parseFloat(document.getElementById('avulso_preco').value);
    if (nome && preco) {
        addCesta('AVULSO', nome, preco);
        fecharModalAvulso();
        document.getElementById('avulso_nome').value='';
        document.getElementById('avulso_preco').value='';
    }
}