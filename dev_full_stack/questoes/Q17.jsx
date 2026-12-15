import React, { useRef, useState } from "react";

export function FormularioDeChamado({ salvar }) {
  // Renderiza o formulário com os estados de envio e erro.

  const [titulo, setTitulo] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [mensagemDeErro, setMensagemDeErro] = useState("");
  const envioEmCurso = useRef(false);

  function alterarTitulo(evento) {
    // Atualiza o título conforme o usuário digita.

    setTitulo(evento.target.value);
  }

  async function enviar(evento) {
    // Salva o título, bloqueia envios simultâneos e trata falhas.

    evento.preventDefault();

    if (envioEmCurso.current) {
      return;
    }

    envioEmCurso.current = true;
    setEnviando(true);
    setMensagemDeErro("");

    try {

      await salvar(titulo);
      setTitulo("");

    } catch (falha) {

      let mensagem = falha?.message;

      if (typeof falha === "string") {
        mensagem = falha;
      }

      setMensagemDeErro(mensagem || "Não foi possível salvar o chamado.");

    } finally {

      envioEmCurso.current = false;
      setEnviando(false);

    }
  }

  let alerta = null;
  
  if (mensagemDeErro) {
    alerta = <p role="alert">{mensagemDeErro}</p>;
  }

  return (
    <form onSubmit={enviar}>
      <label>
        Título
        <input
          value={titulo}
          onChange={alterarTitulo}
          disabled={enviando}
        />
      </label>

      <button type="submit" disabled={enviando}>
        Salvar
      </button>

      {alerta}
    </form>
  );
}

export function ExemploQ17() {
  // Demonstra o estado pendente e os resultados de sucesso e erro.

  async function salvarExemplo(titulo) {
    // Simula um salvamento assíncrono com validação de título.

    await new Promise((resolver) => {
      // Mantém o envio pendente por tempo suficiente para observar o botão.

      setTimeout(resolver, 600);
    });

    if (titulo.trim().length < 3) {
      throw new Error("Informe pelo menos três caracteres.");
    }
  }

  return (
    <>
      <p>Use “ab” para ver a falha e “VPN” para confirmar o salvamento.</p>
      <FormularioDeChamado salvar={salvarExemplo} />
    </>
  );
}
