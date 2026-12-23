import { useState } from 'react';
import {
  COLOR_SWATCHES,
  STUDIO_ASSETS,
  VECTOR_ASSETS,
} from '../domain/assetCatalog';
import { CheckIcon, CopyIcon, DownloadIcon, ICON_PACK_SPECS } from './Icons';

export function AssetKitView() {
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const copyText = async (id: string, value: string) => {
    try {
      await navigator.clipboard.writeText(value);
      setCopiedId(id);
      window.setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1800);
    } catch {
      setCopiedId(null);
    }
  };

  const downloadSvgMarkup = (filename: string, svgMarkup: string) => {
    const blob = new Blob([svgMarkup], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-10">
      <section className="border-b border-[#E4E7EC] pb-6">
        <div className="max-w-2xl">
          <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-[#0F172A]">
            Brand &amp; production asset kit
          </h1>
          <p className="mt-2 text-[15px] leading-relaxed text-[#475569]">
            Production-ready brand icon, geometric studio shapes, vector primitives, 24px
            stroke icon set, and W3C design tokens ready for Figma import and frontend builds.
          </p>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-baseline justify-between">
          <h2 className="font-display text-lg font-bold text-[#0F172A]">
            01. Studio Brand Icon &amp; Geometric Shapes
          </h2>
          <span className="font-mono text-xs text-[#64748B] tabular-nums">
            {STUDIO_ASSETS.length} raster assets
          </span>
        </div>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {STUDIO_ASSETS.map((asset) => (
            <article
              key={asset.id}
              className="flex flex-col justify-between overflow-hidden rounded-lg border border-[#E4E7EC] bg-white"
            >
              <div
                className={`aspect-[16/10] w-full overflow-hidden border-b border-[#E4E7EC] flex items-center justify-center ${
                  asset.id === 'app-icon' ? 'bg-white' : 'bg-[#F1F3F6]'
                }`}
              >
                <img
                  src={asset.src}
                  alt={asset.name}
                  referrerPolicy="no-referrer"
                  className={
                    asset.id === 'app-icon'
                      ? 'h-full w-auto object-contain p-2'
                      : 'h-full w-full object-cover'
                  }
                />
              </div>

              <div className="flex items-center justify-between gap-4 p-5">
                <div className="min-w-0">
                  <h3 className="font-display text-sm font-bold text-[#0F172A] truncate">
                    {asset.name}
                  </h3>
                  <p className="mt-0.5 text-xs text-[#64748B]">
                    {asset.category} · {asset.aspectLabel} · {asset.usage}
                  </p>
                </div>

                <a
                  href={asset.src}
                  download={asset.filename}
                  className="inline-flex h-9 items-center gap-1.5 rounded-md border border-[#CBD5E1] bg-white px-3 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] whitespace-nowrap shrink-0"
                >
                  <DownloadIcon width={14} height={14} />
                  <span>Download</span>
                </a>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-baseline justify-between">
          <h2 className="font-display text-lg font-bold text-[#0F172A]">
            02. Vector Marks &amp; Structural Primitives
          </h2>
          <span className="font-mono text-xs text-[#64748B] tabular-nums">
            {VECTOR_ASSETS.length} SVG files in /public/assets
          </span>
        </div>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {VECTOR_ASSETS.map((asset) => (
            <article
              key={asset.id}
              className="flex flex-col justify-between overflow-hidden rounded-lg border border-[#E4E7EC] bg-white"
            >
              <div className="flex h-36 items-center justify-center border-b border-[#E4E7EC] bg-[#F8F9FB] p-6">
                <img
                  src={asset.path}
                  alt={asset.name}
                  className="max-h-full max-w-full object-contain"
                />
              </div>

              <div className="p-4 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <h3 className="text-sm font-semibold text-[#0F172A] truncate">
                    {asset.name}
                  </h3>
                  <p className="mt-0.5 text-xs text-[#64748B] truncate">{asset.usage}</p>
                </div>
                <a
                  href={asset.path}
                  download={asset.filename}
                  className="inline-flex h-8 items-center gap-1 rounded-md border border-[#CBD5E1] bg-white px-2.5 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] whitespace-nowrap shrink-0"
                >
                  <DownloadIcon width={13} height={13} />
                  <span>SVG</span>
                </a>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-baseline justify-between">
          <h2 className="font-display text-lg font-bold text-[#0F172A]">
            03. Production Interface Icon Set (24px · 1.5px Stroke)
          </h2>
          <span className="font-mono text-xs text-[#64748B] tabular-nums">
            {ICON_PACK_SPECS.length} vector icons
          </span>
        </div>

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          {ICON_PACK_SPECS.map((icon) => {
            const isCopied = copiedId === icon.id;
            return (
              <div
                key={icon.id}
                className="flex flex-col justify-between rounded-lg border border-[#E4E7EC] bg-white p-4"
              >
                <div className="flex items-center justify-between">
                  <div
                    className="flex h-10 w-10 items-center justify-center rounded-md border border-[#E4E7EC] bg-[#F8F9FB]"
                    aria-hidden="true"
                  >
                    <img
                      src={`data:image/svg+xml;utf8,${encodeURIComponent(icon.svgMarkup)}`}
                      alt=""
                      className="h-5 w-5"
                    />
                  </div>
                  <span className="font-mono text-[11px] text-[#64748B]">
                    {icon.category}
                  </span>
                </div>

                <div className="mt-4">
                  <p className="text-xs font-semibold text-[#0F172A]">{icon.name}</p>
                  <p className="font-mono text-[11px] text-[#64748B]">{icon.id}.svg</p>
                </div>

                <div className="mt-3 flex items-center gap-2 border-t border-[#E4E7EC] pt-3">
                  <button
                    type="button"
                    onClick={() => copyText(icon.id, icon.svgMarkup)}
                    className="inline-flex h-8 flex-1 items-center justify-center gap-1 rounded border border-[#CBD5E1] bg-white px-2 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] cursor-pointer"
                  >
                    {isCopied ? (
                      <CheckIcon width={13} height={13} />
                    ) : (
                      <CopyIcon width={13} height={13} />
                    )}
                    <span>{isCopied ? 'Copied' : 'Copy'}</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => downloadSvgMarkup(`${icon.id}.svg`, icon.svgMarkup)}
                    aria-label={`Download ${icon.name} SVG`}
                    className="inline-flex h-8 items-center justify-center rounded border border-[#CBD5E1] bg-white px-2.5 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] cursor-pointer"
                  >
                    <DownloadIcon width={13} height={13} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-baseline justify-between">
          <h2 className="font-display text-lg font-bold text-[#0F172A]">
            04. Color System &amp; Typography Tokens
          </h2>
          <span className="font-mono text-xs text-[#64748B]">
            60% Neutral · 30% Surface · 10% Cobalt
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {COLOR_SWATCHES.map((swatch) => {
            const isCopied = copiedId === swatch.token;
            return (
              <button
                key={swatch.token}
                type="button"
                onClick={() => copyText(swatch.token, swatch.hex)}
                className="flex flex-col overflow-hidden rounded-lg border border-[#E4E7EC] bg-white text-left hover:border-[#CBD5E1] transition-colors cursor-pointer"
              >
                <div
                  className="h-14 w-full border-b border-[#E4E7EC]"
                  style={{ backgroundColor: swatch.hex }}
                />
                <div className="p-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs font-semibold text-[#0F172A]">
                      {isCopied ? 'Copied' : swatch.hex}
                    </span>
                  </div>
                  <p className="mt-1 font-mono text-[11px] text-[#64748B] truncate">
                    {swatch.token}
                  </p>
                  <p className="mt-0.5 text-[11px] text-[#475569]">{swatch.role}</p>
                </div>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}
