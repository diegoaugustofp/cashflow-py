import hmac
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import date
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from api_client import ApiClient
from restaurar import restaurar_banco

st.set_page_config(page_title="cashflow-py | Gestão Financeira", page_icon="💸", layout="wide")

st.title("💸 cashflow-py — Gestão Financeira Pessoal")

# Senha de acesso (variável de ambiente APP_PASSWORD). No Railway ela é obrigatória.
senha_app = os.getenv("APP_PASSWORD", "")
if not senha_app and os.getenv("RAILWAY_ENVIRONMENT_NAME"):
    st.error("APP_PASSWORD não configurada. Acesso bloqueado.")
    st.stop()
if senha_app and not st.session_state.get("autenticado"):
    tentativa = st.text_input("Senha", type="password")
    if tentativa and hmac.compare_digest(tentativa.encode(), senha_app.encode()):
        st.session_state["autenticado"] = True
        st.rerun()
    if tentativa:
        st.error("Senha incorreta.")
    st.stop()


if not ApiClient.verificar_status():
    st.error("⚠️ O servidor Backend (FastAPI) está offline! Inicie-o no terminal com: `uvicorn src.backend.main:app --reload`")
    st.stop()


@st.cache_data(ttl=60)
def carregar_dados_auxiliares():
    return (
        ApiClient.listar_categorias(),
        ApiClient.listar_formas_pagamento(),
        ApiClient.listar_naturezas(),
        ApiClient.listar_tipos_receita(),
    )


# ==========================================
# BARRA LATERAL (Filtros de Período)
# ==========================================
st.sidebar.header("📅 Período de Análise")
hoje = date.today()
mes_selecionado = st.sidebar.selectbox("Mês de Referência", options=list(range(1, 13)), index=hoje.month - 1)
ano_selecionado = st.sidebar.number_input("Ano de Referência", min_value=2020, max_value=2050, value=hoje.year, step=1)

BANCO = Path(__file__).resolve().parents[2] / "data" / "cashflow.db"


def copia_do_banco() -> bytes:
    """Cópia consistente do SQLite, mesmo com o app em uso."""
    with tempfile.TemporaryDirectory() as pasta:
        destino = Path(pasta) / "copia.db"
        with closing(sqlite3.connect(BANCO)) as origem, closing(sqlite3.connect(destino)) as copia:
            origem.backup(copia)
        return destino.read_bytes()


st.sidebar.divider()
st.sidebar.header("💾 Backup")
if st.sidebar.button("Preparar backup", width="stretch"):
    st.sidebar.download_button(
        "⬇️ Baixar banco de dados",
        data=copia_do_banco(),
        file_name=f"cashflow-{hoje:%Y-%m-%d}.db",
        mime="application/octet-stream",
        on_click="ignore",
        width="stretch",
    )

with st.sidebar.expander("♻️ Restaurar banco"):
    if "aviso_restauracao" in st.session_state:
        st.success(st.session_state.pop("aviso_restauracao"))
    arquivo = st.file_uploader("Arquivo .db", type=["db"])
    confirmo = st.checkbox("Entendo que TODOS os dados atuais serão substituídos")
    if st.button("Restaurar", disabled=not (arquivo and confirmo), width="stretch"):
        try:
            totais = restaurar_banco(arquivo.getvalue(), BANCO)
        except ValueError as erro:
            st.error(str(erro))
        else:
            carregar_dados_auxiliares.clear()
            st.session_state["aviso_restauracao"] = (
                f"Restaurado: {totais['despesas']} despesas, {totais['receitas']} receitas, "
                f"{totais['categorias']} categorias."
            )
            st.rerun()

categorias, formas_pagamento, naturezas, tipos_receita = carregar_dados_auxiliares()
despesas = ApiClient.listar_despesas(mes=mes_selecionado, ano=ano_selecionado)
receitas = ApiClient.listar_receitas(mes=mes_selecionado, ano=ano_selecionado)

map_categorias = {c["id"]: c["nome"] for c in categorias}
map_formas = {f["id"]: f["nome"] for f in formas_pagamento}
map_naturezas = {n["id"]: n["nome"] for n in naturezas}
map_tipos_receita = {t["id"]: t["nome"] for t in tipos_receita}


def definir_alerta(percentual):
    if percentual > 100:
        return "🚨 Estourado (>100%)"
    elif percentual >= 80:
        return "⚠️ Atenção (>=80%)"
    return "✅ Normal"

# ==========================================
# MÉTRICAS PRINCIPAIS (KPIs)
# ==========================================
total_receitas = sum(float(r["valor"]) for r in receitas)
total_despesas = sum(float(d["valor"]) for d in despesas)
saldo_mensal = total_receitas - total_despesas

col1, col2, col3 = st.columns(3)
col1.metric("💰 Total de Receitas", f"R$ {total_receitas:,.2f}")
col2.metric("💳 Total de Despesas", f"R$ {total_despesas:,.2f}")
col3.metric("📊 Saldo do Mês", f"R$ {saldo_mensal:,.2f}", delta=f"{saldo_mensal:,.2f}")

st.divider()

# ==========================================
# ABAS DE NAVEGAÇÃO
# ==========================================
aba_dashboard, aba_despesas, aba_receitas, aba_categorias = st.tabs(["📈 Dashboard & Orçamento", "💸 Despesas", "💵 Receitas", "🏷️ Categorias"])

# --- ABA 1: DASHBOARD ---
with aba_dashboard:
    #col_graf, col_lista_c = st.columns((1, 1))

    #with col_graf:
    st.subheader(f"Acompanhamento de Orçamento ({mes_selecionado:02d}/{ano_selecionado})")

    if not categorias:
        st.info("Nenhuma categoria cadastrada. Rode o script `seed.py` para popular os dados iniciais.")
    else:
        gastos_por_cat = {}
        for d in despesas:
            cat_id = d["categoria_id"]
            gastos_por_cat[cat_id] = gastos_por_cat.get(cat_id, 0.0) + float(d["valor"])

        dados_orcamento = []
        dados_tabela = []
        for c in categorias:
            gasto = gastos_por_cat.get(c["id"], 0.0)
            orcamento = float(c["orcamento_mensal"])
            dados_orcamento.append({"Categoria": c["nome"], "Tipo": "Orçamento Previsto", "Valor (R$)": orcamento})
            dados_orcamento.append({"Categoria": c["nome"], "Tipo": "Gasto Realizado", "Valor (R$)": gasto})
            dados_tabela.append({
                "Categoria": c["nome"],
                "Orçamento Previsto": orcamento,
                "Gasto Realizado": gasto,
            })

        df_orcamento = pd.DataFrame(dados_orcamento)
        fig = px.bar(
            df_orcamento,
            x="Categoria",
            y="Valor (R$)",
            color="Tipo",
            barmode="group",
            title="Orçamento Mensal vs. Gasto Atual por Categoria",
            color_discrete_map={"Orçamento Previsto": "#94a3b8", "Gasto Realizado": "#ef4444"},
        )
        st.plotly_chart(fig, width="stretch")

    if categorias:
        #with col_lista_c:
        st.subheader("Orçado x gasto por categoria (mês selecionado)")
        # Cria o DataFrame da tabela
        df_tabela = pd.DataFrame(dados_tabela)

        # Calcula o % consumido (se orçamento > 0, faz a conta; senão, 0.0)
        df_tabela["% Consumido"] = df_tabela.apply(
            lambda linha: (linha["Gasto Realizado"] / linha["Orçamento Previsto"] * 100)
            if linha["Orçamento Previsto"] > 0 else 0.0,
            axis=1
        )

        df_tabela["Status"] = df_tabela["% Consumido"].apply(definir_alerta)

        # 1. Calcula os totais gerais
        total_orcado = df_tabela["Orçamento Previsto"].sum()
        total_gasto = df_tabela["Gasto Realizado"].sum()
        perc_total = (total_gasto / total_orcado * 100) if total_orcado > 0 else 0.0

        # 2. Cria uma linha de resumo com a mesma estrutura de colunas
        linha_total = pd.DataFrame([{
            "Categoria": "TOTAL GERAL",
            "Orçamento Previsto": total_orcado,
            "Gasto Realizado": total_gasto,
            "% Consumido": perc_total,
            "Status": definir_alerta(perc_total),
        }])

        # 3. Junta a tabela original com a linha de total no final
        df_tabela_final = pd.concat([df_tabela, linha_total], ignore_index=True)

        if not categorias:
            st.info("Nenhuma categoria registrada neste período.")
        else:
            st.dataframe(
                df_tabela_final,
                width="stretch",
                hide_index=True,
                column_config={
                    "Orçamento Previsto": st.column_config.NumberColumn(format="R$ %.2f"),
                    "Gasto Realizado": st.column_config.NumberColumn(format="R$ %.2f"),
                    "% Consumido": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )

# --- ABA 2: DESPESAS ---

with aba_despesas:
    col_form, col_lista = st.columns((1, 2))

    with col_form:
        st.subheader("Nova Despesa")
        with st.form("form_despesa", clear_on_submit=True):
            descricao = st.text_input("Descrição*")
            valor = st.number_input("Valor (R$)*", min_value=0.01, step=10.0, format="%.2f")
            data_ref = st.date_input("Data de Referência*", value=date(ano_selecionado, mes_selecionado, 1))
            data_mov = st.date_input("Data de Movimento*", value=hoje)
            status = st.selectbox("Status", options=["Previsto", "Pago"])

            cat_id = st.selectbox("Categoria*", options=list(map_categorias.keys()), format_func=lambda x: map_categorias[x])
            forma_id = st.selectbox("Forma de Pagamento*", options=list(map_formas.keys()), format_func=lambda x: map_formas[x])
            nat_id = st.selectbox("Natureza*", options=list(map_naturezas.keys()), format_func=lambda x: map_naturezas[x])
            obs = st.text_area("Observação")

            if st.form_submit_button("Salvar Despesa", width="stretch"):
                if not descricao.strip():
                    st.warning("Informe uma descrição para a despesa.")
                else:
                    payload = {
                        "descricao": descricao,
                        "valor": valor,
                        "data_referencia": str(data_ref),
                        "data_movimento": str(data_mov),
                        "status": status,
                        "categoria_id": cat_id,
                        "forma_pagamento_id": forma_id,
                        "natureza_id": nat_id,
                        "observacao": obs if obs.strip() else None,
                    }
                    resp = ApiClient.criar_despesa(payload)
                    if resp.status_code == 200:
                        st.success("Despesa salva!")
                        st.rerun()
                    else:
                        st.error(f"Erro ao salvar: {resp.text}")

    with col_lista:
        st.subheader("Lançamentos de Despesas")
        if not despesas:
            st.info("Nenhuma despesa registrada neste período.")
        else:
            df_desp = pd.DataFrame(despesas)
            df_desp["Categoria"] = df_desp["categoria_id"].map(map_categorias)
            df_desp["Pagamento"] = df_desp["forma_pagamento_id"].map(map_formas)
            df_desp["Natureza"] = df_desp["natureza_id"].map(map_naturezas)

            st.dataframe(
                df_desp[["id", "data_referencia", "descricao", "Categoria", "Pagamento", "valor", "status"]],
                width="stretch",
                hide_index=True,
            )

            st.markdown("#### Gerenciar Lançamento")
            c_id, c_pagar, c_excluir = st.columns((2, 1, 1))
            id_selecionado = c_id.selectbox(
                "Selecione o ID da despesa",
                options=[d["id"] for d in despesas],
                format_func=lambda x: f"ID {x} - {next(d['descricao'] for d in despesas if d['id'] == x)}",
            )

            if c_pagar.button("✅ Marcar como Pago", width="stretch"):
                ApiClient.atualizar_despesa(id_selecionado, {"status": "Pago"})
                st.rerun()

            if c_excluir.button("🗑️ Excluir", width="stretch"):
                ApiClient.deletar_despesa(id_selecionado)
                st.rerun()

            desp_atual = next(d for d in despesas if d["id"] == id_selecionado)
            with st.expander(f"✏️ Editar Despesa (ID {id_selecionado})"):
                with st.form(f"form_edit_desp_{id_selecionado}"):
                    edit_desc = st.text_input("Descrição*", value=desp_atual["descricao"])
                    edit_valor = st.number_input("Valor (R$)*", min_value=0.01, value=float(desp_atual["valor"]), step=10.0, format="%.2f")
                    edit_data_ref = st.date_input("Data de Referência*", value=date.fromisoformat(desp_atual["data_referencia"]))
                    edit_data_mov = st.date_input("Data de Movimento*", value=date.fromisoformat(desp_atual["data_movimento"]))

                    opcoes_status = ["Previsto", "Pago"]
                    edit_status = st.selectbox("Status", options=opcoes_status, index=opcoes_status.index(desp_atual["status"]))

                    lista_cats = list(map_categorias.keys())
                    edit_cat = st.selectbox("Categoria*", options=lista_cats, index=lista_cats.index(desp_atual["categoria_id"]), format_func=lambda x: map_categorias[x])

                    lista_formas = list(map_formas.keys())
                    edit_forma = st.selectbox("Forma de Pagamento*", options=lista_formas, index=lista_formas.index(desp_atual["forma_pagamento_id"]), format_func=lambda x: map_formas[x])

                    lista_nats = list(map_naturezas.keys())
                    edit_nat = st.selectbox("Natureza*", options=lista_nats, index=lista_nats.index(desp_atual["natureza_id"]), format_func=lambda x: map_naturezas[x])

                    edit_obs = st.text_area("Observação", value=desp_atual["observacao"] or "")

                    if st.form_submit_button("💾 Salvar Alterações", width="stretch"):
                        payload_edit = {
                            "descricao": edit_desc,
                            "valor": edit_valor,
                            "data_referencia": str(edit_data_ref),
                            "data_movimento": str(edit_data_mov),
                            "status": edit_status,
                            "categoria_id": edit_cat,
                            "forma_pagamento_id": edit_forma,
                            "natureza_id": edit_nat,
                            "observacao": edit_obs if edit_obs.strip() else None,
                        }
                        resp_edit = ApiClient.atualizar_despesa(id_selecionado, payload_edit)
                        if resp_edit.status_code == 200:
                            st.success("Despesa atualizada com sucesso!")
                            st.rerun()
                        else:
                            st.error(f"Erro ao atualizar: {resp_edit.text}")

# --- ABA 3: RECEITAS ---
with aba_receitas:
    col_form_r, col_lista_r = st.columns((1, 2))

    with col_form_r:
        st.subheader("Nova Receita")
        with st.form("form_receita", clear_on_submit=True):
            desc_r = st.text_input("Descrição*")
            valor_r = st.number_input("Valor (R$)*", min_value=0.01, step=50.0, format="%.2f")
            data_ref_r = st.date_input("Data de Referência*", value=date(ano_selecionado, mes_selecionado, 1))
            data_mov_r = st.date_input("Data de Movimento*", value=hoje)
            status_r = st.selectbox("Status", options=["Previsto", "Recebido"])
            tipo_r_id = st.selectbox("Tipo de Receita*", options=list(map_tipos_receita.keys()), format_func=lambda x: map_tipos_receita[x])
            obs_r = st.text_area("Observação")

            if st.form_submit_button("Salvar Receita", width="stretch"):
                if not desc_r.strip():
                    st.warning("Informe uma descrição para a receita.")
                else:
                    payload_r = {
                        "descricao": desc_r,
                        "valor": valor_r,
                        "data_referencia": str(data_ref_r),
                        "data_movimento": str(data_mov_r),
                        "status": status_r,
                        "tipo_receita_id": tipo_r_id,
                        "observacao": obs_r if obs_r.strip() else None,
                    }
                    resp = ApiClient.criar_receita(payload_r)
                    if resp.status_code == 200:
                        st.success("Receita salva!")
                        st.rerun()
                    else:
                        st.error(f"Erro ao salvar: {resp.text}")

    with col_lista_r:
        st.subheader("Lançamentos de Receitas")
        if not receitas:
            st.info("Nenhuma receita registrada neste período.")
        else:
            df_rec = pd.DataFrame(receitas)
            df_rec["Tipo"] = df_rec["tipo_receita_id"].map(map_tipos_receita)

            st.dataframe(
                df_rec[["id", "data_referencia", "descricao", "Tipo", "valor", "status"]],
                width="stretch",
                hide_index=True,
            )

            st.markdown("#### Gerenciar Lançamento")
            r_id, r_receber, r_excluir = st.columns((2, 1, 1))
            id_rec_sel = r_id.selectbox(
                "Selecione o ID da receita",
                options=[r["id"] for r in receitas],
                format_func=lambda x: f"ID {x} - {next(r['descricao'] for r in receitas if r['id'] == x)}",
            )

            if r_receber.button("✅ Marcar como Recebido", width="stretch"):
                ApiClient.atualizar_receita(id_rec_sel, {"status": "Recebido"})
                st.rerun()

            if r_excluir.button("🗑️ Excluir Receita", width="stretch"):
                ApiClient.deletar_receita(id_rec_sel)
                st.rerun()

            rec_atual = next(r for r in receitas if r["id"] == id_rec_sel)
            with st.expander(f"✏️ Editar Receita (ID {id_rec_sel})"):
                with st.form(f"form_edit_rec_{id_rec_sel}"):
                    edit_desc_r = st.text_input("Descrição*", value=rec_atual["descricao"])
                    edit_valor_r = st.number_input("Valor (R$)*", min_value=0.01, value=float(rec_atual["valor"]), step=50.0, format="%.2f")
                    edit_data_ref_r = st.date_input("Data de Referência*", value=date.fromisoformat(rec_atual["data_referencia"]))
                    edit_data_mov_r = st.date_input("Data de Movimento*", value=date.fromisoformat(rec_atual["data_movimento"]))

                    opcoes_status_r = ["Previsto", "Recebido"]
                    edit_status_r = st.selectbox("Status", options=opcoes_status_r, index=opcoes_status_r.index(rec_atual["status"]))

                    lista_tipos_r = list(map_tipos_receita.keys())
                    edit_tipo_r = st.selectbox("Tipo de Receita*", options=lista_tipos_r, index=lista_tipos_r.index(rec_atual["tipo_receita_id"]), format_func=lambda x: map_tipos_receita[x])

                    edit_obs_r = st.text_area("Observação", value=rec_atual["observacao"] or "")

                    if st.form_submit_button("💾 Salvar Alterações", width="stretch"):
                        payload_edit_r = {
                            "descricao": edit_desc_r,
                            "valor": edit_valor_r,
                            "data_referencia": str(edit_data_ref_r),
                            "data_movimento": str(edit_data_mov_r),
                            "status": edit_status_r,
                            "tipo_receita_id": edit_tipo_r,
                            "observacao": edit_obs_r if edit_obs_r.strip() else None,
                        }
                        resp_edit_r = ApiClient.atualizar_receita(id_rec_sel, payload_edit_r)
                        if resp_edit_r.status_code == 200:
                            st.success("Receita atualizada com sucesso!")
                            st.rerun()
                        else:
                            st.error(f"Erro ao atualizar: {resp_edit_r.text}")

# --- ABA 4: CATEGORIAS ---
TIPOS_CATEGORIA = ["Vazio", "Dívida", "Investimento", "Reserva"]


def formulario_categoria(chave, atual):
    nome = st.text_input("Nome*", value=atual.get("nome", ""), max_chars=100, key=f"nome_{chave}")
    orcamento = st.number_input("Orçamento mensal (R$)", min_value=0.0, value=float(atual.get("orcamento_mensal") or 0), step=50.0, format="%.2f", key=f"orc_{chave}")
    tipo_atual = atual.get("tipo") or "Vazio"
    opcoes = TIPOS_CATEGORIA if tipo_atual in TIPOS_CATEGORIA else TIPOS_CATEGORIA + [tipo_atual]
    tipo = st.selectbox("Tipo", options=opcoes, index=opcoes.index(tipo_atual), key=f"tipo_{chave}")
    validade = st.date_input(
        "Validade (opcional)",
        value=date.fromisoformat(atual["validade"]) if atual.get("validade") else None,
        min_value=date(2000, 1, 1),
        max_value=date(2100, 12, 31),
        key=f"val_{chave}",
    )
    return {
        "nome": nome.strip(),
        "orcamento_mensal": orcamento,
        "tipo": tipo,
        "validade": str(validade) if validade else None,
    }


def concluir(resp, mensagem):
    if resp.status_code == 200:
        carregar_dados_auxiliares.clear()
        st.session_state["aviso_categoria"] = mensagem
        st.rerun()
    elif resp.status_code == 409:
        st.error(resp.json()["detail"])
    else:
        st.error(f"Erro: {resp.text}")


with aba_categorias:
    if "aviso_categoria" in st.session_state:
        st.success(st.session_state.pop("aviso_categoria"))

    col_nova, col_editar = st.columns(2)

    with col_nova:
        st.subheader("Nova Categoria")
        with st.form("form_categoria_nova"):
            dados = formulario_categoria("nova", {})
            if st.form_submit_button("Criar Categoria", width="stretch"):
                if not dados["nome"]:
                    st.warning("Informe um nome.")
                else:
                    concluir(ApiClient.criar_categoria(dados), "Categoria criada!")

    with col_editar:
        st.subheader("Editar Categoria")
        if not categorias:
            st.info("Nenhuma categoria cadastrada.")
        else:
            por_id = {c["id"]: c for c in categorias}
            cat_sel = st.selectbox("Categoria", options=list(por_id), format_func=lambda x: por_id[x]["nome"], key="categoria_editada")
            with st.form(f"form_categoria_{cat_sel}"):
                dados = formulario_categoria(cat_sel, por_id[cat_sel])
                if st.form_submit_button("💾 Salvar Alterações", width="stretch"):
                    if not dados["nome"]:
                        st.warning("Informe um nome.")
                    else:
                        concluir(ApiClient.atualizar_categoria(cat_sel, dados), "Categoria atualizada!")
            confirmar = st.checkbox("Confirmo a exclusão desta categoria", key=f"conf_{cat_sel}")
            if st.button("🗑️ Excluir Categoria", disabled=not confirmar, width="stretch"):
                concluir(ApiClient.deletar_categoria(cat_sel), "Categoria excluída!")
