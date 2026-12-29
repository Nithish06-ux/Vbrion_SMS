import dynamic from 'next/dynamic'

// Keep the existing module router mounted across client-side navigation.
export default dynamic(() => import('../src/App.jsx'), {
  ssr: false,
  loading: () => <main role="status" className="p-8">Loading school portal?</main>,
})
