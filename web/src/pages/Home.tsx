export default function Home() {
  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-green-700">Muzigo Solutions</h1>
      <p className="mt-2">A logistics marketplace connecting businesses with verified truckers who bid for jobs.</p>
      <div className="mt-6 flex gap-3">
        <a href="/auth/register" className="bg-green-600 text-white px-4 py-2 rounded">Get Started</a>
        <a href="/auth/login" className="border px-4 py-2 rounded hover:text-orange-600">Login</a>
      </div>
      <section className="mt-10">
        <h2 className="text-xl font-semibold">How it works</h2>
        <ol className="list-decimal ml-6 mt-2 space-y-1">
          <li>Businesses post shipments.</li>
          <li>Truckers submit bids.</li>
          <li>Business accepts, shipment proceeds.</li>
        </ol>
      </section>
    </div>
  );
} 