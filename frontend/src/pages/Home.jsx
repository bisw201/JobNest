import Navbar from "../components/layout/Navbar";
import Hero from "../components/layout/Hero";
import CategorySection from "../components/jobs/CategorySection";
import FeaturedJobs from "../components/jobs/FeaturedJobs";
import Footer from "../components/layout/Footer";

function Home() {
  return (
    <>
      <Navbar />

      <main>
        <Hero />
        <CategorySection />
        <FeaturedJobs />
      </main>

      <Footer />
    </>
  );
}

export default Home;