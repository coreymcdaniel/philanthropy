# Philanthropy

A small, growing collection of notes and resources for giving thoughtfully and supporting nonprofits well.

This repo is a personal place to keep questions worth asking, links I trust for due diligence, and notes I want in one spot as I learn more.

## Contents

- [How to evaluate a nonprofit](guides/how-to-evaluate-a-nonprofit.md)
- [Reading a Form 990](guides/reading-a-form-990.md)
- [Questions to ask before you donate](guides/questions-to-ask-before-you-donate.md)
- [Spotting charity scams](guides/spotting-charity-scams.md)
- [Giving locally through community foundations](guides/giving-locally-through-community-foundations.md)
- [Volunteering effectively](guides/volunteering-effectively.md)
- [Giving well after a disaster](guides/giving-well-after-a-disaster.md)
- [Keeping records for tax-deductible giving (U.S.)](guides/keeping-records-for-tax-deductible-giving.md)
- [Employer matching gifts and recurring gifts](guides/employer-matching-and-recurring-gifts.md)
- [Resource directory, sorted by cause](directory/README.md)
- [Tools: volunteer hours log, deadline tracker, and thank-you letter generator](tools/index.html)
- [Website](#website)
- [Resources](#resources)
- [How to contribute](#how-to-contribute)
- [License](#license)

## How to evaluate a nonprofit

I put a longer, sourced set of notes in [How to evaluate a nonprofit](guides/how-to-evaluate-a-nonprofit.md). It covers confirming an organization's standing, reading its work and finances, using independent evaluators, and deciding whether it is a good fit. There is also a short companion note on [reading a Form 990](guides/reading-a-form-990.md), a list of [questions to ask before you donate](guides/questions-to-ask-before-you-donate.md), notes on [spotting charity scams](guides/spotting-charity-scams.md), a short guide to [giving locally through community foundations](guides/giving-locally-through-community-foundations.md), notes on [volunteering effectively](guides/volunteering-effectively.md), a short guide to [giving well after a disaster](guides/giving-well-after-a-disaster.md), notes on [keeping records for tax-deductible giving](guides/keeping-records-for-tax-deductible-giving.md), and notes on [employer matching gifts and recurring gifts](guides/employer-matching-and-recurring-gifts.md).

## Resources

- [Charity Navigator](https://www.charitynavigator.org/) — Independent ratings and financial information on a wide range of nonprofits. See also their [methodology](https://www.charitynavigator.org/about-us/our-methodology/).
- [GuideStar](https://www.guidestar.org/) — Nonprofit profiles, IRS filings, and organizational data. GuideStar is part of [Candid](https://candid.org/).
- [GiveWell](https://www.givewell.org/) — In-depth research on high-impact giving, with a focus on cost-effectiveness.
- [IRS Charities and Nonprofits](https://www.irs.gov/charities-and-nonprofits) — Official information on tax-exempt organizations, including how to confirm an organization's status. See also [About Form 990](https://www.irs.gov/forms-pubs/about-form-990) and [Form 990 resources and tools](https://www.irs.gov/charities-non-profits/form-990-resources-and-tools).
- [BBB Wise Giving Alliance](https://give.org/) — Charity reviews, [tips for donors](https://give.org/tips-for-donors), and the [Standards for Charity Accountability](https://give.org/bbb-standards-for-charity-accountability).
- [CharityWatch](https://www.charitywatch.org/) — Independent evaluations of nonprofit spending and accountability.
- [Giving What We Can](https://www.givingwhatwecan.org/) — Guidance on effective giving and where donations can do the most good.
- [Community Foundations National Standards](https://www.cfstandards.org/) — Accreditation standards for U.S. community foundations, plus a [locator for accredited foundations](https://www.cfstandards.org/about-us/community-foundation-locator). The Council on Foundations also has an [interactive map](https://web.cof.org/cfl-all/Map.aspx). See [Giving locally through community foundations](guides/giving-locally-through-community-foundations.md).

- [Donation Receipt Generator](https://coreymcdaniel.github.io/donation-receipt-generator/) — Free, browser-based 501(c)(3) donation receipt and year-end giving summary generator for small nonprofits, churches, youth groups, and booster clubs.

## Tools

The [tools page](tools/index.html) has three free tools that run in the browser, with no account and no tracking:

- [Volunteer hours log](tools/volunteer-hours.html) records the date, organization, activity, and hours for each time you volunteer, shows totals by organization, and downloads the log as a CSV file or prints it.
- [Deadline tracker](tools/deadline-tracker.html) keeps track of matching gift forms, volunteer shifts, pledges, thank-you notes, and grant or filing deadlines, shows what is overdue or coming up, and saves deadlines as a calendar (.ics) file with a reminder the day before.
- [Thank-you letter generator](tools/thank-you-letter.html) writes a personalized thank-you letter for donors and volunteers, shows a live preview that you can edit, and lets you copy, download, or print the letter.

Each tool saves its entries only in the browser's local storage on the visitor's device. The tool pages are kept in `tools/` and are added to the site by the build script.

## Website

These notes are also published as a website at [coreymcdaniel.github.io/philanthropy](https://coreymcdaniel.github.io/philanthropy/). The pages in `docs/` are generated from the Markdown files by `python3 scripts/build_site.py`, so edits should be made in the Markdown. The same script also writes a "Page not found" page (`docs/404.html`) that GitHub Pages shows when an address does not exist. It also adds a "More guides" list at the end of each guide, adds a canonical link to each page and writes `docs/sitemap.xml` and `docs/robots.txt`, which list the pages for search engines.

## Resource directory

The [resource directory](directory/README.md) sorts public resources by cause: charity evaluators and public filings, disaster relief, hunger and basic needs, health, education and youth, housing and community development, environmental conservation, volunteering and pro bono skills, and open-source and nonprofit technology tools.

## How to contribute

If you have a resource that would belong here, please see [CONTRIBUTING.md](CONTRIBUTING.md). The easiest way is to open an issue with the resource template, or send a pull request.

To check the links in these notes, run `python3 scripts/check_links.py` from the repository root. It lists each link and reports any that are broken or missing. If you notice a link that no longer works, please open an issue.

## License

These notes are shared under a [Creative Commons Attribution 4.0 International License](LICENSE). The official license is also at [creativecommons.org/licenses/by/4.0/](https://creativecommons.org/licenses/by/4.0/).
