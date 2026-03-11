import { Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { ApplicationsPage } from './features/applications/ApplicationsPage'
import { ApplicationDetailPage } from './features/applications/ApplicationDetailPage'
import { EditApplicationPage } from './features/applications/EditApplicationPage'
import { NewApplicationPage } from './features/applications/NewApplicationPage'
import { LendersPage } from './features/lenders/LendersPage'
import { LenderDetailPage } from './features/lenders/LenderDetailPage'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<ApplicationsPage />} />
        <Route path="/applications/new" element={<NewApplicationPage />} />
        <Route path="/applications/:id" element={<ApplicationDetailPage />} />
        <Route path="/applications/:id/edit" element={<EditApplicationPage />} />
        <Route path="/lenders" element={<LendersPage />} />
        <Route path="/lenders/:id" element={<LenderDetailPage />} />
      </Routes>
    </Layout>
  )
}

export default App
