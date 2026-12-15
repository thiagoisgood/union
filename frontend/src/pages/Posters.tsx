import { api } from "../api";
import { useApi } from "../hooks";

function fileUrl(name: string) {
  return `/api/posters/file/${encodeURIComponent(name)}`;
}

export function Posters() {
  const { data, loading, error } = useApi(api.posters, []);
  const items = data?.items ?? [];

  return (
    <>
      <section className="page-head">
        <p className="kicker">PRINT POSTERS</p>
        <h1>海报下载</h1>
        <p className="lede">
          将已核实的陕西联合动态与数据制作成打印级海报：300 DPI、A4 尺寸、四边 3mm 出血并带裁切线，
          下载后可直接打印。每张海报均标注核对来源，并带有 YUJINGAI 标识。
        </p>
        <div className="page-stats">
          <div>
            <strong>{items.length}</strong>
            <span>可下载海报</span>
          </div>
          <div>
            <strong>300</strong>
            <span>DPI 分辨率</span>
          </div>
          <div>
            <strong>3mm</strong>
            <span>四边出血</span>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <p className="kicker">DOWNLOAD</p>
          <h2>打印级海报</h2>
          <p className="section-note">
            {data?.print_note ?? "按 A4 实际尺寸打印，沿四角裁切线裁切即可去掉出血。"}
            {data?.generated_at ? ` 生成于 ${data.generated_at}。` : ""}
          </p>
        </div>

        {error && (
          <div className="state-box">
            <p>{error}</p>
          </div>
        )}
        {loading && <div className="skeleton skeleton-card" />}
        {!loading && !error && items.length === 0 && (
          <div className="state-box">
            <p>暂无海报，请稍后再来。</p>
          </div>
        )}

        <div className="poster-grid">
          {items.map((p) => (
            <article className="card poster-card" key={p.id}>
              <a
                className="poster-thumb"
                href={fileUrl(p.png)}
                target="_blank"
                rel="noreferrer noopener"
                aria-label={`查看 ${p.title} 海报大图`}
              >
                <img src={fileUrl(p.thumb)} alt={`${p.title} 海报预览`} loading="lazy" />
              </a>
              <div className="poster-body">
                <div className="poster-top">
                  <span className="chip">{p.category_label}</span>
                  <time>{p.date}</time>
                </div>
                <h3>{p.title}</h3>
                <p>{p.summary}</p>
                <p className="poster-source">
                  核对来源：{p.source_name}
                  {p.source_url && (
                    <>
                      {" · "}
                      <a href={p.source_url} target="_blank" rel="noreferrer noopener">
                        原文 ↗
                      </a>
                    </>
                  )}
                </p>
                <div className="poster-actions">
                  <a
                    className="btn btn-solid"
                    href={fileUrl(p.png)}
                    download={`${p.id}-A4-300dpi-bleed.png`}
                  >
                    下载 PNG（300 DPI 出血版）
                  </a>
                  <a
                    className="btn btn-ghost"
                    href={fileUrl(p.pdf)}
                    download={`${p.id}-A4-bleed.pdf`}
                  >
                    下载 PDF
                  </a>
                </div>
              </div>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
