import { useEffect, useState } from 'react'
import { Activity, BellRing, ChartNoAxesCombined, FlaskConical, LayoutDashboard, Map, Menu, RadioTower, Waves, X } from 'lucide-react'
import { Link, NavLink, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { Analysis } from './pages/Analysis'
import { Dashboard } from './pages/Dashboard'
import { MapPage } from './pages/MapPage'
import { Stations } from './pages/Stations'
import { Warnings } from './pages/Warnings'
import { defaultSource, getApiData, type DataSource } from './data/api'
import { getMonitoringData } from './data/simulation'
import type { MonitoringData } from './data/monitoring'

const navigation = [
  { path: '/', title: 'Genel Bakış', description: 'Örnek ölçümler, bölgesel risk durumları ve son uyarılar.', icon: LayoutDashboard, Page: Dashboard },
  { path: '/risk-haritasi', title: 'Risk Haritası', description: 'İzleme bölgelerini ve risk seviyelerini keşfedin.', icon: Map, Page: MapPage },
  { path: '/veri-analizi', title: 'Veri Analizi', description: 'Yağış ve su seviyesi ölçümlerini tarih ve bölgeye göre inceleyin.', icon: ChartNoAxesCombined, Page: Analysis },
  { path: '/erken-uyarilar', title: 'Erken Uyarılar', description: 'Uyarı kayıtlarını risk seviyesine, bölgeye ve tarihe göre inceleyin.', icon: BellRing, Page: Warnings },
  { path: '/izleme-istasyonlari', title: 'İzleme İstasyonları', description: 'İstasyonların konumlarını, ölçümlerini ve bağlantı durumlarını görün.', icon: RadioTower, Page: Stations },
]

// Dashboard shell adapted from TailAdmin's AppLayout. See LICENSE-TailAdmin.md.
function AppLayout({ source, onSourceChange }: { source: DataSource; onSourceChange: (value: DataSource) => void }) {
  const { pathname } = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)
  const page = navigation.find(item => item.path === pathname)
  const title = page?.title ?? 'Sayfa bulunamadı'

  useEffect(() => {
    document.title = title + ' | SelRisk'
    window.scrollTo(0, 0)
  }, [title])

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="sidebar-top">
        <Link className="brand" to="/" onClick={() => setMenuOpen(false)}>
          <span className="brand-icon"><Waves size={26} aria-hidden /></span>
          <span>Sel<span className="brand-accent">Risk</span><small>Sel riski izleme</small></span>
        </Link>
        <button className="menu-toggle button" aria-controls="main-nav" aria-expanded={menuOpen} aria-label={menuOpen ? 'Menüyü kapat' : 'Menüyü aç'} onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>
      <nav id="main-nav" aria-label="Ana menü" className={menuOpen ? 'nav is-open' : 'nav'}>
        {navigation.map(({ path, title, icon: Icon }) => <NavLink key={path} to={path} end onClick={() => setMenuOpen(false)}>
          <Icon size={19} aria-hidden />{title}
        </NavLink>)}
      </nav>
      <div className="sidebar-footer"><Activity size={19} aria-hidden /> Üniversite projesi</div>
    </aside>
    <div className="main-shell">
      <header className="topbar">
        <span className="hidden items-center gap-2 sm:flex"><Activity size={17} aria-hidden /> İzleme merkezi</span>
        <label className="simulation-pill"><FlaskConical size={15} aria-hidden />
          <span className="sr-only">Veri kaynağı</span>
          <select value={source} onChange={event => onSourceChange(event.target.value === 'api' ? 'api' : 'simulation')}>
            <option value="simulation">Yerel simülasyon</option>
            <option value="api">API · PostgreSQL</option>
          </select>
        </label>
      </header>
      <main className="main-content">
        <div className="mb-5">
          <h1>{title}</h1>
          {page && <p className="muted mt-2">{page.description}</p>}
        </div>
        <div className="simulation-note"><FlaskConical size={17} aria-hidden />
          <p>{source === 'api' ? 'Kayıtlar PostgreSQL’den gelir. Risk ve uyarılar eğitim amaçlıdır.' : 'Sabit örnek ölçümler, risk seviyeleri ve uyarılar gösteriliyor.'} Canlı izleme ve sel tahmini sunulmaz.</p>
        </div>
        <Outlet />
        <footer className="page-footer">SelRisk · Bulut Bilişim ve Sanallaştırma Projesi</footer>
      </main>
    </div>
  </div>
}

export function App() {
  const [source, setSource] = useState<DataSource>(defaultSource)
  const [revision, setRevision] = useState(0)
  const [result, setResult] = useState<{ source: DataSource; data?: MonitoringData; error?: string }>()
  const refresh = () => setRevision(value => value + 1)
  useEffect(() => {
    const controller = new AbortController()
    const request = source === 'api' ? getApiData(controller.signal) : getMonitoringData()
    request.then(data => {
      if (!controller.signal.aborted) setResult({ source, data })
    }).catch(error => {
      if (!controller.signal.aborted) {
        setResult({ source, error: error instanceof Error ? error.message : 'Veriler yüklenemedi.' })
      }
    })
    return () => controller.abort()
  }, [source, revision])

  const current = result?.source === source ? result : undefined
  function changeSource(value: DataSource) {
    setResult(undefined)
    setSource(value)
  }
  function retry() {
    setResult(undefined)
    refresh()
  }

  return <Routes><Route element={<AppLayout source={source} onSourceChange={changeSource} />}>
    {navigation.map(({ path, Page }) => <Route key={path} path={path} element={
      current?.data ? <Page {...current.data} onSaved={source === 'api' ? refresh : undefined} /> : (
        <div className="panel p-5">
          {current?.error ? <>
            <p role="alert" className="mb-3 text-rose-300">{current.error}</p>
            <button className="button sm:w-auto" onClick={retry}>Tekrar dene</button>
          </> : <p role="status">Veriler yükleniyor…</p>}
        </div>
      )
    } />)}
    <Route path="*" element={<Link className="text-link" to="/">Genel bakışa dön</Link>} />
  </Route></Routes>
}
