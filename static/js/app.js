document.addEventListener("DOMContentLoaded", () => {
  // Prevent browser context menu on non-input elements for native desktop feel
  window.addEventListener("contextmenu", (e) => {
    if (!["INPUT", "TEXTAREA"].includes(e.target.tagName)) {
      e.preventDefault();
    }
  });

  // Elements
  const tabUrl = document.getElementById("tabUrl");
  const tabUpload = document.getElementById("tabUpload");
  const panelUrl = document.getElementById("panelUrl");
  const panelUpload = document.getElementById("panelUpload");
  const ytUrlInput = document.getElementById("ytUrlInput");
  const btnInspectVideo = document.getElementById("btnInspectVideo");
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");

  const videoPreviewCard = document.getElementById("videoPreviewCard");
  const previewThumb = document.getElementById("previewThumb");
  const previewTitle = document.getElementById("previewTitle");
  const previewUploader = document.getElementById("previewUploader");
  const previewDuration = document.getElementById("previewDuration");
  const previewViews = document.getElementById("previewViews");

  const profileSelect = document.getElementById("profileSelect");
  const channelDescInput = document.getElementById("channelDescInput");
  const profileGoalText = document.getElementById("profileGoalText");
  const profileToneText = document.getElementById("profileToneText");
  const profileMatchedTag = document.getElementById("profileMatchedTag");

  // New Overlay Panel Controls
  const overlayStyleSelect = document.getElementById("overlayStyleSelect");
  const hookPositionSelect = document.getElementById("hookPositionSelect");
  const showEyebrowToggle = document.getElementById("showEyebrowToggle");
  const showLowerThirdToggle = document.getElementById("showLowerThirdToggle");
  const lowerThirdToggleWrapper = document.getElementById("lowerThirdToggleWrapper");
  const fontSizeSlider = document.getElementById("fontSizeSlider");
  const fontSizeScaleLabel = document.getElementById("fontSizeScaleLabel");
  const outlineStrengthSlider = document.getElementById("outlineStrengthSlider");
  const outlineStrengthLabel = document.getElementById("outlineStrengthLabel");

  const numShortsSelect = document.getElementById("numShortsSelect");
  const themeSelect = document.getElementById("themeSelect");
  const layoutSelect = document.getElementById("layoutSelect");
  const btnGenerate = document.getElementById("btnGenerate");

  const progressCard = document.getElementById("progressCard");
  const progressStepTitle = document.getElementById("progressStepTitle");
  const progressPercent = document.getElementById("progressPercent");
  const progressFill = document.getElementById("progressFill");
  const progressStatus = document.getElementById("progressStatus");

  const resultsSection = document.getElementById("resultsSection");
  const resultsCountBadge = document.getElementById("resultsCountBadge");
  const shortsContainer = document.getElementById("shortsContainer");

  const btnSettingsModal = document.getElementById("btnSettingsModal");
  const settingsModal = document.getElementById("settingsModal");
  const btnCloseModal = document.getElementById("btnCloseModal");
  const btnSaveApiKey = document.getElementById("btnSaveApiKey");
  const geminiApiKeyInput = document.getElementById("geminiApiKeyInput");

  // State
  let activeSourceType = "url";
  let activeFileId = null;
  let activeVideoInfo = null;
  let pollInterval = null;
  let profilesData = {};

  // Native In-App Toast System (Eliminates browser "127.0.0.1 says" alerts)
  function showToast(message, type = "info") {
    let container = document.getElementById("desktopToastContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "desktopToastContainer";
      container.className = "desktop-toast-container";
      document.body.appendChild(container);
    }

    const toast = document.createElement("div");
    toast.className = `desktop-toast ${type}`;
    const icon = type === "success" ? "✅" : (type === "error" ? "⚠️" : "ℹ️");
    toast.innerHTML = `
      <span class="desktop-toast-icon">${icon}</span>
      <span class="desktop-toast-msg">${message}</span>
    `;
    container.appendChild(toast);

    requestAnimationFrame(() => toast.classList.add("show"));

    setTimeout(() => {
      toast.classList.remove("show");
      setTimeout(() => toast.remove(), 300);
    }, 3500);
  }

  // Load profiles from backend
  async function loadProfiles() {
    try {
      const res = await fetch("/api/profiles");
      if (res.ok) {
        const data = await res.json();
        data.profiles.forEach(p => {
          profilesData[p.id] = p;
        });
        updateProfilePreview(profileSelect.value);
      }
    } catch (e) {
      console.warn("Could not fetch profiles from API, using fallback", e);
    }
  }
  loadProfiles();

  async function updateProfilePreview(profileId) {
    const profileExtraBox = document.getElementById("profileExtraBox");
    const profileBannedText = document.getElementById("profileBannedText");
    const profileTagsText = document.getElementById("profileTagsText");

    if (profileId === "custom") {
      const desc = channelDescInput.value.trim();
      try {
        const res = await fetch("/api/interpret-profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ description: desc })
        });
        if (res.ok) {
          const data = await res.json();
          const p = data.profile;
          profileGoalText.textContent = p.goal;
          profileToneText.textContent = `${p.tone}. ${p.hook_rules}`;
          if (profileExtraBox) {
            profileExtraBox.style.display = "block";
            profileBannedText.textContent = (p.banned_patterns && p.banned_patterns.length) ? p.banned_patterns.join(", ") : "None";
            profileTagsText.textContent = (p.seed_tags && p.seed_tags.length) ? p.seed_tags.map(t => '#' + t.replace(/\s+/g, '')).join(" ") : "None";
          }
          if (p.default_overlay_style) {
            overlayStyleSelect.value = p.default_overlay_style;
            handleStyleChange();
          }
          return;
        }
      } catch (e) {
        console.warn("Failed to interpret custom profile", e);
      }
      profileGoalText.textContent = "Custom creator goal defined by your description.";
      profileToneText.textContent = "Custom creator tone.";
      overlayStyleSelect.value = "clean";
      handleStyleChange();
      return;
    }

    const prof = profilesData[profileId];
    if (prof) {
      profileGoalText.textContent = prof.goal;
      profileToneText.textContent = `${prof.tone}. ${prof.hook_rules}`;
      if (profileExtraBox) {
        profileExtraBox.style.display = "block";
        profileBannedText.textContent = (prof.banned_patterns && prof.banned_patterns.length) ? prof.banned_patterns.join(", ") : "None";
        profileTagsText.textContent = (prof.seed_tags && prof.seed_tags.length) ? prof.seed_tags.map(t => '#' + t.replace(/\s+/g, '')).join(" ") : "None";
      }
      if (prof.default_overlay_style) {
        overlayStyleSelect.value = prof.default_overlay_style;
        handleStyleChange();
      }
    }
  }

  function handleStyleChange() {
    if (overlayStyleSelect.value === "minimal") {
      showLowerThirdToggle.disabled = true;
      showLowerThirdToggle.checked = false;
      lowerThirdToggleWrapper.style.opacity = "0.5";
      lowerThirdToggleWrapper.style.cursor = "not-allowed";
    } else {
      showLowerThirdToggle.disabled = false;
      lowerThirdToggleWrapper.style.opacity = "1";
      lowerThirdToggleWrapper.style.cursor = "pointer";
    }
  }

  overlayStyleSelect.addEventListener("change", handleStyleChange);

  // Sliders listeners
  fontSizeSlider.addEventListener("input", () => {
    fontSizeScaleLabel.textContent = `${fontSizeSlider.value}%`;
  });

  const strengthLabels = {
    "1": "1 (Subtle)",
    "2": "2 (Light)",
    "3": "3 (Medium)",
    "4": "4 (Bold)",
    "5": "5 (Heavy)"
  };
  outlineStrengthSlider.addEventListener("input", () => {
    outlineStrengthLabel.textContent = strengthLabels[outlineStrengthSlider.value] || outlineStrengthSlider.value;
  });

  profileSelect.addEventListener("change", () => {
    profileMatchedTag.style.display = "none";
    updateProfilePreview(profileSelect.value);
  });

  // Channel description auto-matching or custom interpretation debounce
  let descDebounce = null;
  channelDescInput.addEventListener("input", () => {
    clearTimeout(descDebounce);
    const desc = channelDescInput.value.trim();

    descDebounce = setTimeout(async () => {
      if (profileSelect.value === "custom") {
        updateProfilePreview("custom");
        return;
      }
      if (desc.length < 5) return;

      try {
        const res = await fetch("/api/match-profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ description: desc })
        });
        if (res.ok) {
          const data = await res.json();
          if (data.matched_id && profileSelect.value !== data.matched_id) {
            profileSelect.value = data.matched_id;
            profileMatchedTag.style.display = "inline-block";
            profileMatchedTag.textContent = `Matched: ${data.profile.name}`;
            updateProfilePreview(data.matched_id);
          }
        }
      } catch (err) {
        console.warn("Auto-match error", err);
      }
    }, 350);
  });

  // Load saved API key (persistent backend storage + localStorage sync)
  async function loadInitialSettings() {
    try {
      const res = await fetch("/api/settings");
      if (res.ok) {
        const data = await res.json();
        if (data.gemini_api_key) {
          geminiApiKeyInput.value = data.gemini_api_key;
          localStorage.setItem("GEMINI_API_KEY", data.gemini_api_key);
          return;
        }
      }
    } catch (e) {
      console.warn("Could not fetch persistent settings", e);
    }
    const savedKey = localStorage.getItem("GEMINI_API_KEY");
    if (savedKey) {
      geminiApiKeyInput.value = savedKey;
      fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ gemini_api_key: savedKey })
      }).catch(() => {});
    }
  }
  loadInitialSettings();

  // Tabs
  tabUrl.addEventListener("click", () => {
    activeSourceType = "url";
    tabUrl.classList.add("active");
    tabUpload.classList.remove("active");
    panelUrl.style.display = "block";
    panelUpload.style.display = "none";
  });

  tabUpload.addEventListener("click", () => {
    activeSourceType = "upload";
    tabUpload.classList.add("active");
    tabUrl.classList.remove("active");
    panelUpload.style.display = "block";
    panelUrl.style.display = "none";
  });

  // Modal handlers
  btnSettingsModal.addEventListener("click", () => settingsModal.style.display = "flex");
  btnCloseModal.addEventListener("click", () => settingsModal.style.display = "none");
  btnSaveApiKey.addEventListener("click", async () => {
    const key = geminiApiKeyInput.value.trim();
    try {
      await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ gemini_api_key: key })
      });
      if (key) {
        localStorage.setItem("GEMINI_API_KEY", key);
        showToast("Gemini API key saved permanently!", "success");
      } else {
        localStorage.removeItem("GEMINI_API_KEY");
        showToast("API key cleared.", "info");
      }
    } catch (err) {
      if (key) {
        localStorage.setItem("GEMINI_API_KEY", key);
        showToast("API key saved locally.", "success");
      } else {
        localStorage.removeItem("GEMINI_API_KEY");
        showToast("API key cleared.", "info");
      }
    }
    settingsModal.style.display = "none";
  });

  function formatDuration(sec) {
    if (!sec) return "0:00";
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  }

  function formatViews(n) {
    if (!n) return "-";
    if (n >= 1000000) return (n / 1000000).toFixed(1) + "M views";
    if (n >= 1000) return (n / 1000).toFixed(1) + "K views";
    return n + " views";
  }

  // Inspect YouTube Video
  btnInspectVideo.addEventListener("click", async () => {
    const url = ytUrlInput.value.trim();
    if (!url) {
      showToast("Please enter a YouTube video URL first.", "error");
      return;
    }

    btnInspectVideo.disabled = true;
    btnInspectVideo.textContent = "⏳ Inspecting...";

    try {
      const res = await fetch("/api/video-info", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Failed to inspect video.");

      activeVideoInfo = data.info;
      previewTitle.textContent = data.info.title;
      previewUploader.textContent = data.info.uploader;
      previewDuration.textContent = formatDuration(data.info.duration);
      previewViews.textContent = formatViews(data.info.view_count);
      previewThumb.src = data.info.thumbnail || "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=400";
      videoPreviewCard.style.display = "flex";
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      btnInspectVideo.disabled = false;
      btnInspectVideo.textContent = "🔍 Inspect Video";
    }
  });

  // Upload Handlers
  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files.length) handleFileUpload(e.dataTransfer.files[0]);
  });
  fileInput.addEventListener("change", () => {
    if (fileInput.files.length) handleFileUpload(fileInput.files[0]);
  });

  async function handleFileUpload(file) {
    const formData = new FormData();
    formData.append("file", file);
    dropzone.innerHTML = `<div class="dropzone-icon">⏳</div><h3>Uploading ${file.name}...</h3>`;

    try {
      const res = await fetch("/api/upload", { method: "POST", body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Upload failed");

      activeFileId = data.info.file_id;
      activeVideoInfo = data.info;

      previewTitle.textContent = data.info.title;
      previewUploader.textContent = data.info.uploader;
      previewDuration.textContent = formatDuration(data.info.duration);
      previewViews.textContent = "Local File";
      previewThumb.src = "https://images.unsplash.com/photo-1574717024653-61fd2cf4d44d?w=400";
      videoPreviewCard.style.display = "flex";

      dropzone.innerHTML = `<div class="dropzone-icon">✅</div><h3>${file.name} ready!</h3><p style="color:var(--text-muted);font-size:13px;">Click to replace</p>`;
    } catch (err) {
      showToast(err.message, "error");
      dropzone.innerHTML = `<div class="dropzone-icon">📤</div><h3>Drag & Drop video file here, or click to browse</h3>`;
    }
  }

  // Generate Action
  btnGenerate.addEventListener("click", async () => {
    const numShorts = parseInt(numShortsSelect.value, 10);
    const profileId = profileSelect.value;
    const channelDesc = channelDescInput.value.trim() || undefined;
    const themeVal = themeSelect.value === "auto" ? null : themeSelect.value;
    const layoutMode = layoutSelect.value;
    const apiKey = geminiApiKeyInput.value.trim() || undefined;

    let payload = {
      num_shorts: numShorts,
      profile_id: profileId,
      channel_description: channelDesc,
      theme: themeVal,
      layout_mode: layoutMode,
      gemini_api_key: apiKey,
      overlay_style: overlayStyleSelect.value,
      hook_position: hookPositionSelect.value,
      show_eyebrow: showEyebrowToggle.checked,
      show_lower_third: showLowerThirdToggle.checked && overlayStyleSelect.value !== "minimal",
      font_size_scale: parseFloat(fontSizeSlider.value) / 100.0,
      outline_strength: parseInt(outlineStrengthSlider.value, 10)
    };

    if (activeSourceType === "url") {
      const url = ytUrlInput.value.trim();
      if (!url) {
        showToast("Please enter a YouTube video URL first.", "error");
        return;
      }
      payload.url = url;
    } else {
      if (!activeFileId) {
        showToast("Please upload a video file first.", "error");
        return;
      }
      payload.file_id = activeFileId;
    }

    btnGenerate.disabled = true;
    progressCard.style.display = "block";
    progressFill.style.width = "5%";
    progressPercent.textContent = "5%";
    progressStepTitle.textContent = "Starting Adaptive Shorts Pipeline...";
    progressStatus.textContent = `Applying ${profileSelect.options[profileSelect.selectedIndex].text} profile rules...`;
    resultsSection.style.display = "none";

    try {
      const res = await fetch("/api/generate-shorts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Failed to start generation");

      startPolling(data.job_id);
    } catch (err) {
      showToast(err.message, "error");
      btnGenerate.disabled = false;
      progressCard.style.display = "none";
    }
  });

  // Polling
  function startPolling(jobId) {
    if (pollInterval) clearInterval(pollInterval);

    pollInterval = setInterval(async () => {
      try {
        const res = await fetch(`/api/progress/${jobId}`);
        if (!res.ok) return;

        const data = await res.json();
        const percent = data.percent || 0;

        progressFill.style.width = `${percent}%`;
        progressPercent.textContent = `${percent}%`;
        progressStatus.textContent = data.message || "Processing...";

        if (data.status === "completed") {
          clearInterval(pollInterval);
          btnGenerate.disabled = false;
          progressStepTitle.textContent = "Generation Complete! 🎉";
          renderResults(data.results, data.source_meta, data.profile);
        } else if (data.status === "failed") {
          clearInterval(pollInterval);
          btnGenerate.disabled = false;
          progressStepTitle.textContent = "Processing Failed";
          progressStatus.textContent = data.error || "An error occurred.";
          showToast("Generation failed: " + (data.error || "Please check server logs."), "error");
        }
      } catch (e) {
        console.error("Polling error", e);
      }
    }, 1200);
  }

  function setupCopyButton(btn, textToCopy) {
    btn.addEventListener("click", () => {
      navigator.clipboard.writeText(textToCopy).then(() => {
        const origText = btn.innerHTML;
        btn.innerHTML = "✓ Copied!";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.innerHTML = origText;
          btn.classList.remove("copied");
        }, 2000);
      });
    });
  }

  // Render Results with Profile Fit and Adaptive Elements
  function renderResults(shorts, sourceMeta, profileInfo) {
    if (!shorts || shorts.length === 0) {
      showToast("No shorts were generated.", "error");
      return;
    }

    shortsContainer.innerHTML = "";
    resultsCountBadge.textContent = `${shorts.length} Shorts Ready (${profileInfo ? profileInfo.name : 'Adaptive'})`;

    shorts.forEach((short) => {
      const seo = short.seo;
      const card = document.createElement("div");
      card.className = "short-card";

      // Hashtags HTML
      const hashtagsHtml = (seo.hashtags || [])
        .map(tag => `<span class="hashtag-pill">${tag}</span>`)
        .join(" ");

      card.innerHTML = `
        <!-- Left: 9:16 Mobile Mockup Video Player -->
        <div class="mockup-container">
          <div class="mobile-frame">
            <video class="mobile-video" controls loop playsinline preload="metadata">
              <source src="${short.video_url}" type="video/mp4">
              Your browser does not support the video tag.
            </video>
          </div>
          <a href="${short.video_url}" download="Short_Part_${short.clip_index}.mp4" class="btn-download-short">
            ⬇️ Download Short #${short.clip_index} (.MP4)
          </a>
        </div>

        <!-- Right: Profile-Adaptive YouTube SEO & Metadata Center -->
        <div class="meta-panel">
          <div class="meta-top">
            <div style="font-size: 18px; font-weight: 800;">
              Part ${short.clip_index} (${short.duration}s Clip) • ${short.profile_name || 'Channel Short'}
            </div>
            <!-- Honest Profile Fit Metric (Replaces Virality Score) -->
            <div style="display: flex; flex-direction: column; align-items: flex-end; gap: 4px;">
              <div class="badge-virality" style="${seo.profile_fit_score === 100 ? 'background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4);' : (seo.profile_fit_score >= 80 ? 'background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4);' : 'background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4);')}">
                🎯 ${seo.profile_fit_score}% Profile Fit
              </div>
              ${(seo.failed_rules && seo.failed_rules.length > 0) ? `
                <div style="font-size: 11px; color: #f87171; background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.25); border-radius: 4px; padding: 2px 6px;">
                  ⚠️ Failed: ${seo.failed_rules.join("; ")}
                </div>
              ` : `
                <div style="font-size: 11px; color: #34d399;">
                  ✓ All rules passed
                </div>
              `}
            </div>
          </div>

          <!-- Strategy & Profile Goal Alignment with Rule Breakdown -->
          <div style="font-size: 13px; color: var(--text-muted); background: rgba(255,255,255,0.03); padding: 10px 14px; border-radius: var(--radius-sm); border-left: 3px solid ${seo.profile_fit_score === 100 ? '#10b981' : (seo.profile_fit_score >= 80 ? 'var(--accent-blue)' : '#ef4444')};">
            <div><strong>Profile Alignment:</strong> ${seo.profile_fit_reasoning}</div>
            ${seo.rule_checks ? `
              <div style="margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px;">
                ${seo.rule_checks.map(rc => `
                  <span style="font-size: 11px; padding: 2px 8px; border-radius: 4px; ${rc.passed ? 'background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3);' : 'background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3);'}">
                    ${rc.passed ? '✓' : '✗'} ${rc.name}
                  </span>
                `).join("")}
              </div>
            ` : ''}
          </div>

          <!-- Section 1: Tailored Title -->
          <div class="meta-section">
            <div class="section-head">
              <span class="section-label">📌 YouTube Title</span>
              <button class="btn-copy btn-copy-title">📋 Copy Title</button>
            </div>
            <div class="meta-text title-text" style="font-weight: 700; color: #fff;">${seo.title}</div>
          </div>

          <!-- Section 2: Profile Description -->
          <div class="meta-section">
            <div class="section-head">
              <span class="section-label">📝 Description</span>
              <button class="btn-copy btn-copy-desc">📋 Copy Description</button>
            </div>
            <div class="meta-text desc-text" style="font-size: 13px;">${seo.description}</div>
          </div>

          <!-- Section 3: High-Ranking YouTube Tags -->
          <div class="meta-section">
            <div class="section-head">
              <span class="section-label">🏷️ YouTube Studio Tags</span>
              <button class="btn-copy btn-copy-tags">📋 Copy Tags</button>
            </div>
            <div class="meta-text tags-text" style="font-size: 13px; color: #94a3b8;">${seo.tags}</div>
          </div>

          <!-- Section 4: Target Hashtags (Clean Whole-Words) -->
          <div class="meta-section">
            <div class="section-head">
              <span class="section-label">#️⃣ Key Hashtags</span>
              <button class="btn-copy btn-copy-hashtags">📋 Copy All</button>
            </div>
            <div class="hashtags-container">
              ${hashtagsHtml}
            </div>
          </div>

          <!-- Section 5: Profile-Specific Publishing Checklist -->
          <div class="meta-section" style="border-color: #2b3952;">
            <div class="section-label" style="margin-bottom: 6px; color: var(--accent-blue);">💡 Profile Publishing Checklist</div>
            <ul style="font-size: 12px; color: #cbd5e1; padding-left: 18px; line-height: 1.6;">
              ${(seo.posting_checklist || []).map(tip => `<li>${tip}</li>`).join("")}
            </ul>
            <div style="margin-top: 10px; font-size: 12px; color: #e2e8f0; background: #131b26; padding: 8px 12px; border-radius: 6px;">
              <strong>Suggested Pinned Comment:</strong> ${seo.pinned_comment_suggestion}
            </div>
          </div>
        </div>
      `;

      shortsContainer.appendChild(card);

      // Copy buttons
      setupCopyButton(card.querySelector(".btn-copy-title"), seo.title);
      setupCopyButton(card.querySelector(".btn-copy-desc"), seo.description);
      setupCopyButton(card.querySelector(".btn-copy-tags"), seo.tags);
      setupCopyButton(card.querySelector(".btn-copy-hashtags"), (seo.hashtags || []).join(" "));
    });

    resultsSection.style.display = "block";
    resultsSection.scrollIntoView({ behavior: "smooth" });
  }

  // Heartbeat to keep desktop server process alive while window is open
  setInterval(() => {
    fetch("/api/heartbeat").catch(() => {});
  }, 4000);
});
