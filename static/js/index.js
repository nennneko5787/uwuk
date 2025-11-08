let nowTSToken = null;

async function startBot(token, content) {
  if (token == "") {
    log.innerHTML =
      '<span class="has-text-danger">Error: トークンが空欄です</span><br/>' +
      log.innerHTML;
    return;
  }

  if (content == "") {
    log.innerHTML =
      '<span class="has-text-danger">Error: メッセージが空欄です</span><br/>' +
      log.innerHTML;
    return;
  }

  const response = await fetch("/api/start", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: token },
    body: JSON.stringify({ tsToken: nowTSToken, content: content }),
  });
  if (response.status != 200) {
    log.innerHTML =
      '<span class="has-text-danger">Error: ボットの起動に失敗しました(トークンは正しいですか？)</span><br/>' +
      log.innerHTML;

    return;
  }

  const jsonData = await response.json();

  log.innerHTML =
    `<span class="has-text-success">Success: ボットの起動に成功しました。 /${jsonData.commandName} コマンドを実行して、スパムを開始してください。</span><br/>` +
    log.innerHTML;
}

async function checkBot(token) {
  if (token == "") {
    log.innerHTML =
      '<span class="has-text-danger">Error: トークンが空欄です</span><br/>' +
      log.innerHTML;
    return;
  }

  const response = await fetch("/api/check", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: token },
    body: JSON.stringify({ tsToken: nowTSToken }),
  });
  if (response.status != 200) {
    log.innerHTML =
      '<span class="has-text-danger">Error: ボットの情報照会に失敗しました(トークンは正しいですか？)</span><br/>' +
      log.innerHTML;

    return;
  }

  const jsonData = await response.json();

  log.innerHTML =
    `<span class="has-text-primary">Info: 残り時間->${jsonData.limit}</span><br/>` +
    log.innerHTML;
}

async function stopBot(token) {
  if (token == "") {
    log.innerHTML =
      '<span class="has-text-danger">Error: トークンが空欄です</span><br/>' +
      log.innerHTML;
    return;
  }

  const response = await fetch("/api/stop", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: token },
    body: JSON.stringify({ tsToken: nowTSToken }),
  });
  if (response.status != 200) {
    log.innerHTML =
      '<span class="has-text-danger">Error: ボットの強制停止に失敗しました(トークンは正しいですか？)</span><br/>' +
      log.innerHTML;

    return;
  }

  const jsonData = await response.json();

  log.innerHTML =
    `<span class="has-text-success">Success: ボットの強制停止を行いました。</span><br/>` +
    log.innerHTML;
}

function resetTS() {
  const runButton = document.getElementById("run");
  const checkButton = document.getElementById("check");
  const stopButton = document.getElementById("stop");

  runButton.disabled = true;
  checkButton.disabled = true;
  stopButton.disabled = true;

  nowTSToken = null;
  document.querySelector("#turnstile-container").innerHTML = "";
  turnstile.render("#turnstile-container", {
    sitekey: "0x4AAAAAAB_xKge-6N3tI0HJ",
    size: "flexible",
    callback: (token) => {
      runButton.disabled = false;
      checkButton.disabled = false;
      stopButton.disabled = false;

      nowTSToken = token;
    },
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const tokenInput = document.getElementById("token");
  const contentInput = document.getElementById("content");

  const runButton = document.getElementById("run");
  const checkButton = document.getElementById("check");
  const stopButton = document.getElementById("stop");

  const log = document.getElementById("log");

  turnstile.render("#turnstile-container", {
    sitekey: "0x4AAAAAAB_xKge-6N3tI0HJ",
    size: "flexible",
    callback: (token) => {
      runButton.disabled = false;
      checkButton.disabled = false;
      stopButton.disabled = false;

      nowTSToken = token;
    },
  });

  runButton.addEventListener("click", async () => {
    const token = tokenInput.value;
    const content = contentInput.value;

    try {
      await startBot(token, content);
    } finally {
      resetTS();
    }
  });

  checkButton.addEventListener("click", async () => {
    const token = tokenInput.value;

    try {
      await checkBot(token);
    } finally {
      resetTS();
    }
  });

  stopButton.addEventListener("click", async () => {
    const token = tokenInput.value;

    try {
      await stopBot(token);
    } finally {
      resetTS();
    }
  });
});
