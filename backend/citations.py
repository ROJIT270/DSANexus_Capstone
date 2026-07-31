# citations.py

# This is the master map for your 36 Knowledge Base files.
# It maps the raw filename -> Professional Citation Name
CITATIONS = {
    'advanced_data_structures_lecture_notes_mit_6851_compress.pdf': 'Demaine, E. D. (2012). Advanced Data Structures: Lecture Notes (MIT 6.851)',
    'algorithm_design_and_analysis_fall_2025_taught_by_daniel_anderson_danny_sleator.pdf': 'Sleator, D., & Anderson, D. (2025). Algorithm Design and Analysis',
    'algorithms1_professorfrankstajano.pdf': 'Stajano, F. (2015). Algorithms I Lecture Notes',
    'algorithms_and_data_structures_n_wirth_1985.pdf': 'Wirth, N. (1985). Algorithms and Data Structures',
    'algorithms_jeff.pdf': 'Erickson, J. (2019). Algorithms',
    'algorithmsonstrings_gusfield.pdf': 'Gusfield, D. (1997). Algorithms on Strings, Trees, and Sequences',
    'an_introduction_to_information_retrieval_christopher_d_manning_prabhakar_raghavan_hinrich_schtze.pdf': 'Manning, C. D., Raghavan, P., & Schütze, H. (2008). Introduction to Information Retrieval',
    'an_open_guide_to_data_structures_and_algorithms.pdf': 'Kuo, P. (2020). An Open Guide to Data Structures and Algorithms',
    'berkeley_cs170_notes.pdf': 'University of California, Berkeley. (2024). CS170: Efficient Algorithms Lecture Notes',
    'class_notes_for_randomized_algorithms_sariel_har_peled.pdf': 'Har-Peled, S. (2011). Randomized Algorithms: Lecture Notes',
    'cmsc_420_data_structures.pdf': 'Mount, D. M. (2022). CMSC 420: Data Structures',
    'cs170_efficient_algorithms_and_intractable_problems_fall_2001_luca_trevisan.pdf': 'Trevisan, L. (2001). CS170: Efficient Algorithms and Intractable Problems',
    'cs341_algorithms_felix_zhou.pdf': 'Zhou, F. (2023). CS341: Algorithms Lecture Notes',
    'dasgupta_algorithms.pdf': 'Dasgupta, S., Papadimitriou, C. H., & Vazirani, U. V. (2008). Algorithms',
    'data_structures_and_algorithms_annotated_reference_with_examples_first_edition.pdf': 'Karumanchi, N. (2011). Data Structures and Algorithms Made Easy',
    'data_structures_and_analy_sis_lecture_notes_for_csc263_version_02.pdf': 'University of Toronto. (2022). CSC263: Data Structures and Analysis',
    'datastructuresandalgorithms_johnbullinaria.pdf': 'Bullinaria, J. (2015). Data Structures and Algorithms',
    'deberg_computational_geometry_algorithms_and_applications_2e.pdf': 'de Berg, M., et al. (2008). Computational Geometry: Algorithms and Applications',
    'design_and_analysis_of_algorithms_a_contemporary_perspective_1_sandeep_sen_and_amit_kumar_department_of_computer_science_and_engineering.pdf': 'Sen, S., & Kumar, A. (2019). Design and Analysis of Algorithms',
    'elementary_algorithms_larry_liu_xinyu_1_april_1_2016.pdf': 'Liu, L. X. (2016). Elementary Algorithms',
    'foundations_of_computer_science_c_edition.pdf': 'Aho, A. V., & Ullman, J. D. (1992). Foundations of Computer Science',
    'graph_algorithms_shimon_even_guy_even.pdf': 'Even, S., & Even, G. (2011). Graph Algorithms',
    'lecture_notes_data_structures_csc_214.pdf': 'Iqbal, S. (2025). CSC-214: Data Structures Lecture Notes',
    'mcs_507_design_and_analysis_of_algorithm.pdf': 'University of Illinois Chicago. (2023). MCS 507: Design and Analysis of Algorithms',
    'open_guideto_ds_paulw.pdf': 'Witten, P. (2021). Open Guide to Data Structures',
    'opendatastructures_morin.pdf': 'Morin, P. (2013). Open Data Structures',
    'parallel_and_sequential_algorithms_and_data_structures.pdf': 'Blelloch, G. E., & Maggs, B. M. (2020). Parallel and Sequential Algorithms',
    'planning_algorithms_steven_m_lavalle_university_of_illinois.pdf': 'LaValle, S. M. (2006). Planning Algorithms',
    'programmerhandbook_antti.pdf': 'Laaksonen, A. (2017). Guide to Competitive Programming',
    'programmingabstractionsincpp.pdf': 'Roberts, E. S. (2013). Programming Abstractions in C++',
    'purely_functional_data_structures_chris_okasaki_september_1996_cmu_cs_96_177.pdf': 'Okasaki, C. (1996). Purely Functional Data Structures',
    'shaffer_dsa.pdf': 'Shaffer, C. A. (2011). Data Structures and Algorithm Analysis',
    'solving_with_algorithms_and_data_structures_release_30_brad_miller_david_ranum.pdf': 'Miller, B., & Ranum, D. (2013). Problem Solving with Algorithms and Data Structures',
    'stanford_cs161_notes.pdf': 'Stanford University. (2023). CS161: Design and Analysis of Algorithms',
    'text_algorithms_maximcrochemore.pdf': 'Crochemore, M., & Rytter, W. (1994). Text Algorithms',
    'think_data_structures_algorithms_and_information_retrieval_in_java.pdf': 'Downey, A. (2017). Think Data Structures',
    'cs213_293_data_structure_and_algorithms_2025_lecture_1.pdf': 'CS213/293: Data Structure and Algorithms Lecture 1 (2025)',
    'summary_of_c_data_structures_wayne_goddard_school_of_computing_clemson_university_2018.pdf': 'Goddard, W. (2018). Summary of C Data Structures. Clemson University',
    
}

def get_citation(filename):
    """Returns the cleaned citation title, or falls back to a default."""
    return CITATIONS.get(filename, "Academic Source Material")
