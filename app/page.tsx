"use client";

import dynamic from "next/dynamic";
import { useEffect, useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";
import { useUiStore } from "../lib/store";
import { Switch } from "@headlessui/react";
import clsx from "clsx";
import { API_BASE_URL } from "../lib/config";

function HomePage() {
  const { t } = useTranslation();
  const {
    tenants,
    apiKeys,
    groups,
    rules,
    logs,
    loadTenants,
    createTenant,
    issueApiKey,
    fetchApiKeys,
    createGroup,
    fetchGroups,
    createRule,
    fetchRules,
    fetchLogs,
    selectedTenantId,
    setTenantId,
  } = useUiStore();
  const [apiKey, setApiKey] = useState<string>("");
  const [translate, setTranslate] = useState<boolean>(false);

  const tenantForm = useForm({ defaultValues: { name: "", display_name: "", locale: "en" } });
  const apiKeyForm = useForm({ defaultValues: { name: "Default" } });
  const groupForm = useForm({ defaultValues: { name: "", telegram_chat_id: "", locale: "en" } });
  const ruleForm = useForm({
    defaultValues: {
      name: "",
      priority: 100,
      match_keywords: "",
      match_regex: "",
      target_group_id: "",
      translation_locale: "en",
      ai_policy: "",
    },
  });

  useEffect(() => {
    void loadTenants();
  }, [loadTenants]);

  const selectedTenant = useMemo(
    () => tenants.find((tenant) => tenant.id === selectedTenantId),
    [selectedTenantId, tenants]
  );

  useEffect(() => {
    if (!selectedTenant && tenants.length > 0) {
      setTenantId(tenants[0].id);
    }
  }, [selectedTenant, tenants, setTenantId]);

  useEffect(() => {
    if (selectedTenantId) {
      void fetchApiKeys(selectedTenantId);
    }
  }, [selectedTenantId, fetchApiKeys]);

  useEffect(() => {
    if (selectedTenantId && apiKey) {
      void fetchGroups(selectedTenantId, apiKey);
      void fetchRules(selectedTenantId, apiKey);
      void fetchLogs(selectedTenantId, apiKey);
    }
  }, [selectedTenantId, apiKey, fetchGroups, fetchRules, fetchLogs]);

  const onCreateTenant = tenantForm.handleSubmit(async (values) => {
    await createTenant(values);
    tenantForm.reset();
  });

  const onIssueKey = apiKeyForm.handleSubmit(async (values) => {
    if (!selectedTenantId) return;
    await issueApiKey(selectedTenantId, values.name);
    apiKeyForm.reset();
  });

  const onCreateGroup = groupForm.handleSubmit(async (values) => {
    if (!selectedTenantId || !apiKey) return;
    await createGroup(selectedTenantId, values, apiKey);
    groupForm.reset();
  });

  const onCreateRule = ruleForm.handleSubmit(async (values) => {
    if (!selectedTenantId || !apiKey) return;
    await createRule(selectedTenantId, {
      ...values,
      match_keywords: values.match_keywords
        ? values.match_keywords
            .split(",")
            .map((item) => item.trim())
            .filter((item) => item.length > 0)
        : undefined,
      target_group_id: values.target_group_id ? Number(values.target_group_id) : undefined,
      translate,
    }, apiKey);
    ruleForm.reset();
    setTranslate(false);
  });

  return (
    <main>
      <section className="card mb-8">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h1 className="text-3xl font-semibold text-white">{t("heroTitle")}</h1>
            <p className="text-sm text-white/70">{t("heroSubtitle")}</p>
            <p className="mt-2 text-xs text-white/50">Backend API: {API_BASE_URL}</p>
          </div>
          <div className="flex flex-col gap-3 md:flex-row">
            <select
              className="rounded-lg border border-white/20 bg-black/40 px-3 py-2 text-sm"
              value={selectedTenantId ?? ""}
              onChange={(event) => setTenantId(Number(event.target.value))}
            >
              <option value="">Select tenant…</option>
              {tenants.map((tenant) => (
                <option key={tenant.id} value={tenant.id}>
                  {tenant.display_name}
                </option>
              ))}
            </select>
            <input
              className="rounded-lg border border-primary-500/40 bg-black/40 px-3 py-2 text-sm"
              placeholder="API key"
              value={apiKey}
              onChange={(event) => setApiKey(event.target.value.trim())}
            />
          </div>
        </div>
      </section>

      <div className="grid gap-6 md:grid-cols-2">
        <section className="card">
          <h2 className="text-lg font-medium text-white">{t("createTenant")}</h2>
          <form onSubmit={onCreateTenant} className="mt-4 flex flex-col gap-3">
            <input className="input" placeholder="slug" {...tenantForm.register("name", { required: true })} />
            <input className="input" placeholder="Display" {...tenantForm.register("display_name", { required: true })} />
            <select className="input" {...tenantForm.register("locale")}>
              <option value="en">English</option>
              <option value="de">Deutsch</option>
            </select>
            <button type="submit" className="btn">
              {t("createTenant")}
            </button>
          </form>
        </section>

        <section className="card">
          <h2 className="text-lg font-medium text-white">{t("apiKeys")}</h2>
          <form onSubmit={onIssueKey} className="mt-4 flex flex-col gap-3">
            <input className="input" placeholder="Label" {...apiKeyForm.register("name", { required: true })} />
            <button type="submit" className="btn">
              {t("apiKeys")}
            </button>
          </form>
          <ul className="mt-4 space-y-2 text-sm text-white/70">
            {apiKeys.map((key) => (
              <li key={key.id} className="rounded border border-white/10 p-3">
                <p className="font-semibold text-white">{key.name}</p>
                <p className="break-all text-xs text-white/60">
                  {key.token ? key.token : "•••••••"}
                </p>
              </li>
            ))}
          </ul>
        </section>

        <section className="card">
          <h2 className="text-lg font-medium text-white">{t("addGroup")}</h2>
          <form onSubmit={onCreateGroup} className="mt-4 flex flex-col gap-3">
            <input className="input" placeholder="Group name" {...groupForm.register("name", { required: true })} />
            <input className="input" placeholder="Telegram chat id" {...groupForm.register("telegram_chat_id", { required: true })} />
            <select className="input" {...groupForm.register("locale")}>
              <option value="en">English</option>
              <option value="de">Deutsch</option>
            </select>
            <button type="submit" className="btn">
              {t("addGroup")}
            </button>
          </form>
          <ul className="mt-4 space-y-2 text-sm text-white/70">
            {groups.map((group) => (
              <li key={group.id} className="rounded border border-white/10 p-3">
                <p className="font-semibold text-white">{group.name}</p>
                <p>{group.telegram_chat_id}</p>
                <p className="text-xs text-white/50">{group.locale}</p>
              </li>
            ))}
          </ul>
        </section>

        <section className="card">
          <h2 className="text-lg font-medium text-white">{t("addRule")}</h2>
          <form onSubmit={onCreateRule} className="mt-4 flex flex-col gap-3">
            <input className="input" placeholder="Name" {...ruleForm.register("name", { required: true })} />
            <input
              type="number"
              className="input"
              placeholder="Priority"
              {...ruleForm.register("priority", { valueAsNumber: true })}
            />
            <input className="input" placeholder="Keywords (comma separated)" {...ruleForm.register("match_keywords")}/>
            <input className="input" placeholder="Regex" {...ruleForm.register("match_regex")} />
            <select className="input" {...ruleForm.register("target_group_id")}> 
              <option value="">Select group</option>
              {groups.map((group) => (
                <option key={group.id} value={group.id}>
                  {group.name}
                </option>
              ))}
            </select>
            <div className="flex items-center justify-between rounded-lg border border-white/10 bg-white/5 px-3 py-2">
              <span className="text-sm text-white/80">Enable translation</span>
              <Switch
                checked={translate}
                onChange={setTranslate}
                className={clsx(
                  translate ? "bg-primary-500" : "bg-white/20",
                  "relative inline-flex h-6 w-12 items-center rounded-full transition"
                )}
              >
                <span
                  className={clsx(
                    translate ? "translate-x-6" : "translate-x-1",
                    "inline-block h-4 w-4 transform rounded-full bg-white transition"
                  )}
                />
              </Switch>
            </div>
            {translate ? (
              <select className="input" {...ruleForm.register("translation_locale")}> 
                <option value="en">English</option>
                <option value="de">Deutsch</option>
              </select>
            ) : null}
            <input className="input" placeholder="AI policy label" {...ruleForm.register("ai_policy")} />
            <button type="submit" className="btn">
              {t("addRule")}
            </button>
          </form>
          <ul className="mt-4 space-y-2 text-sm text-white/70">
            {rules.map((rule) => (
              <li key={rule.id} className="rounded border border-white/10 p-3">
                <p className="font-semibold text-white">{rule.name}</p>
                <p className="text-xs text-white/50">Priority {rule.priority}</p>
              </li>
            ))}
          </ul>
        </section>
      </div>

      <section className="card mt-6">
        <h2 className="text-lg font-medium text-white">{t("logs")}</h2>
        <div className="mt-4 space-y-3 text-sm text-white/70">
          {logs.map((log) => (
            <article key={log.id} className="rounded border border-white/10 p-3">
              <p className="text-xs text-white/50">#{log.id} · {new Date(log.created_at).toLocaleString()}</p>
              <p className="font-semibold text-white">Chat {log.source_chat_id}</p>
              <p className="text-xs text-white/50">Forwarded: {log.forwarded_chat_ids.join(", ")}</p>
              <p>Status: {log.processing_status}</p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}

export default dynamic(() => Promise.resolve(HomePage), {
  ssr: false,
});
